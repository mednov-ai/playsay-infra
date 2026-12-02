"""Lesson-safe promotion: every refusal stops before the next production change."""

import importlib.util
import json
import os
import pathlib
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/promote-production-release.py"
spec = importlib.util.spec_from_file_location("promote", SCRIPT)
promote = importlib.util.module_from_spec(spec)
spec.loader.exec_module(promote)

RELEASE = "release/01.008.03"
INFRA_SHA = "b" * 40
PLATFORM_SHA = "a" * 40
DIGESTS = {"vocabulary-service": "sha256:" + "1" * 64, "api-gateway": "sha256:" + "2" * 64,
           "web-app": "sha256:" + "3" * 64, "keyboard-app": "sha256:" + "4" * 64}
CANDIDATE_YAML = f"""schemaVersion: 1
status: ready
releaseBranch: "{RELEASE}"
baseRelease: "release/01.008.02"
releaseKind: "hotfix"
platformCommit: "{PLATFORM_SHA}"
affectedTargets:
  - "api-gateway"
  - "vocabulary-service"
  - "web-app"
  - "keyboard-app"
validationSuites:
  - "smoke-syntax"
"""
VALUES = 'image:\n  tag: "x"\n  digest: "{digest}"\nbuild:\n  commit: abc\n'
CLEAR = {"observations": [{"healthy": True, "valid": True, "age": 1, "nonzero": {}},
                          {"healthy": True, "valid": True, "age": 0.5, "nonzero": {}}], "lessonWindows": 0}
ALL_APPS = ["playsay-prod-root", "api-gateway", "vocabulary-service", "web-app", "keyboard-app", "keycloak"]


class FakeProduction:
    """Simulates the guest: activity readings, backup/restore and ArgoCD applications."""

    def __init__(self):
        self.calls = []
        self.gates = []  # queued gate documents; CLEAR when empty
        self.restore_ok = True
        self.pod_digest_override = {}
        self.apps = {name: {"target": "release/01.008.02", "revision": "c" * 40, "sync": "Synced",
                            "health": "Healthy", "phase": "Succeeded"} for name in ALL_APPS}

    def app_json(self, name):
        app = self.apps[name]
        return {"metadata": {"name": name},
                "spec": {"source": {"targetRevision": app["target"]}, "destination": {"namespace": "playsay-prod"}},
                "status": {"sync": {"status": app["sync"], "revision": app["revision"]},
                           "health": {"status": app["health"]}, "operationState": {"phase": app["phase"]}}}

    def remote(self, command, stdin=None, timeout=900):
        self.calls.append(command)
        if command == "python3 -I -":
            return json.dumps(self.gates.pop(0) if self.gates else CLEAR)
        if command == "sudo bash -s":
            return "backup=/var/backups/playsay/stack-upgrade-prod-20261203T101010Z\ndumps=4\nchecksums=ok\n"
        if command.startswith("sudo bash -s -- "):
            if not self.restore_ok:
                raise promote.PromotionError("remote command failed (1)")
            return "isolated_restore=ok\n"
        args = shlex.split(command)[2:]
        if args[:4] == ["-n", "argocd", "get", "application"]:
            return json.dumps(self.app_json(args[4]))
        if args[:4] == ["-n", "argocd", "get", "applications"]:
            return json.dumps({"items": [self.app_json(n) for n in self.apps]})
        if args[:4] == ["-n", "argocd", "patch", "application"]:
            patch = json.loads(args[args.index("-p") + 1])
            app = self.apps[args[4]]
            if "spec" in patch:
                app["target"] = patch["spec"]["source"]["targetRevision"]
                # Root sync rewrites every child's target revision; ArgoCD then compares
                # unaffected children at the new revision and they stay Synced.
                for child_name, child in self.apps.items():
                    child["target"] = app["target"]
                    if child_name not in DIGESTS:
                        child["revision"] = INFRA_SHA
            app.update(revision=INFRA_SHA, sync="Synced", health="Healthy", phase="Succeeded")
            return "patched\n"
        if args[2:4] == ["get", "pods"]:
            items = []
            for target, digest in DIGESTS.items():
                running = self.pod_digest_override.get(target, digest)
                items.append({"metadata": {"name": f"{target}-1", "labels": {"app.kubernetes.io/name": target}},
                              "status": {"containerStatuses": [{"ready": True, "restartCount": 0,
                                                                "imageID": f"ghcr.io/x@{running}"}]}})
            return json.dumps({"items": items})
        raise AssertionError(f"unexpected remote command {command}")

    def patches(self):
        return [shlex.split(c)[6] for c in self.calls if " patch application " in c]


def fake_git(*args, cwd=None, timeout=120):
    if args[0] == "fetch":
        return ""
    if args[0] == "show":
        ref, path = args[1].split(":", 1)
        if path == "argocd-apps/prod/release-candidate.yaml":
            return CANDIDATE_YAML
        if path == "argocd-apps/prod/current-release.txt":
            return "release/01.008.02\n"
        if path.startswith("helm-charts/"):
            return VALUES.format(digest=DIGESTS[path.split("/")[1]])
        if path.startswith("scripts/"):
            return "#!/bin/sh\n"
    raise AssertionError(f"unexpected git {args}")


def fake_remote_head(repo, branch):
    return {RELEASE: INFRA_SHA if repo == promote.ROOT else PLATFORM_SHA, "develop": "d" * 40}[branch]


class PromotionTest(unittest.TestCase):
    def setUp(self):
        self.prod = FakeProduction()
        self.schema_ok = True
        self.smoke_calls = []
        patches = [
            mock.patch.object(promote, "remote", self.prod.remote),
            mock.patch.object(promote, "git", fake_git),
            mock.patch.object(promote, "remote_head", fake_remote_head),
            mock.patch.object(promote, "schema_convergence", self.fake_schema),
            mock.patch.object(promote, "run_smoke", lambda marker=None: self.smoke_calls.append(marker)),
            mock.patch.object(promote.time, "sleep", lambda seconds: None),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.report = os.path.join(self.tmp.name, "report.json")

    def fake_schema(self, candidate, platform_repo):
        if not self.schema_ok:
            raise promote.PromotionError("schema convergence blocked: email-service pending")

    def run_apply(self):
        with mock.patch.dict(os.environ, {"PLAYSAY_PRODUCTION_PROMOTION_CONFIRM": f"PROMOTE:{RELEASE}"}):
            return promote.main(["--apply", RELEASE, "--platform-repo", self.tmp.name, "--report", self.report])

    def test_happy_path_switches_root_then_server_then_client_and_writes_report(self):
        self.assertEqual(self.run_apply(), 0)
        self.assertEqual(self.prod.patches(),
                         ["playsay-prod-root", "api-gateway", "vocabulary-service", "web-app", "keyboard-app"])
        report = json.loads(pathlib.Path(self.report).read_text())
        self.assertEqual(report["outcome"], "ok")
        names = [step["name"] for step in report["steps"]]
        self.assertEqual(names[:6], ["candidate", "current root", "activity gate", "backup and isolated restore",
                                     "schema convergence", "activity gate before root"])
        self.assertIn("sync api-gateway+vocabulary-service", names)
        self.assertLess(names.index("sync api-gateway+vocabulary-service"), names.index("sync web-app+keyboard-app"))
        self.assertTrue(all("seconds" in step for step in report["steps"]))
        self.assertEqual(self.smoke_calls, [None])

    def test_apply_without_exact_confirmation_changes_nothing(self):
        for value in (None, "PROMOTE:release/01.008.02", "yes"):
            env = {} if value is None else {"PLAYSAY_PRODUCTION_PROMOTION_CONFIRM": value}
            with mock.patch.dict(os.environ, env, clear=False):
                if value is None:
                    os.environ.pop("PLAYSAY_PRODUCTION_PROMOTION_CONFIRM", None)
                code = promote.main(["--apply", RELEASE, "--platform-repo", self.tmp.name, "--report", self.report])
            self.assertEqual(code, 2)
        self.assertEqual(self.prod.calls, [])

    def test_check_mode_is_read_only(self):
        code = promote.main(["--check", RELEASE, "--platform-repo", self.tmp.name, "--report", self.report])
        self.assertEqual(code, 0)
        self.assertEqual(self.prod.patches(), [])
        self.assertFalse(any(c.startswith("sudo bash") for c in self.prod.calls))

    def test_failed_restore_stops_before_root_switch(self):
        self.prod.restore_ok = False
        self.assertEqual(self.run_apply(), 1)
        self.assertEqual(self.prod.patches(), [])
        self.assertEqual(json.loads(pathlib.Path(self.report).read_text())["outcome"], "stopped")

    def test_schema_drift_stops_before_root_switch(self):
        self.schema_ok = False
        self.assertEqual(self.run_apply(), 1)
        self.assertEqual(self.prod.patches(), [])

    def test_activity_between_groups_keeps_clients_on_the_old_release(self):
        busy = json.loads(json.dumps(CLEAR))
        busy["observations"][1]["nonzero"] = {"livekit_participants": 2}
        # gates: check, before root, before server group, before client group (busy)
        self.prod.gates = [CLEAR, CLEAR, CLEAR, busy]
        self.assertEqual(self.run_apply(), 1)
        self.assertEqual(self.prod.patches(), ["playsay-prod-root", "api-gateway", "vocabulary-service"])
        self.assertEqual(self.smoke_calls, [])

    def test_wrong_running_digest_fails_and_names_the_application(self):
        self.prod.pod_digest_override["web-app"] = "sha256:" + "9" * 64
        self.assertEqual(self.run_apply(), 1)
        report = json.loads(pathlib.Path(self.report).read_text())
        failed = [step for step in report["steps"] if step["result"] == "failed"][0]
        self.assertEqual(failed["name"], "runtime verification")
        self.assertIn("web-app", failed["error"])
        self.assertEqual(self.smoke_calls, [])

    def test_candidate_not_ready_or_mismatched_is_refused_before_any_remote_call(self):
        global CANDIDATE_YAML
        original = CANDIDATE_YAML
        try:
            for broken in (original.replace("status: ready", "status: building"),
                           original.replace(PLATFORM_SHA, "e" * 40),
                           original.replace('baseRelease: "release/01.008.02"', 'baseRelease: "release/01.008.00"')):
                CANDIDATE_YAML = broken
                self.prod.calls.clear()
                self.assertEqual(self.run_apply(), 1)
                self.assertEqual(self.prod.calls, [])
        finally:
            CANDIDATE_YAML = original

    def test_root_not_on_current_release_is_refused(self):
        self.prod.apps["playsay-prod-root"]["target"] = "release/01.008.01"
        code = promote.main(["--check", RELEASE, "--platform-repo", self.tmp.name, "--report", self.report])
        self.assertEqual(code, 1)
        self.assertEqual(self.prod.patches(), [])


class GateEvaluationTest(unittest.TestCase):
    def reading(self, **changes):
        document = json.loads(json.dumps(CLEAR))
        for key, value in changes.items():
            if key == "windows":
                document["lessonWindows"] = value
            else:
                document["observations"][1][key] = value
        return document

    def test_clear_reading_passes(self):
        self.assertEqual(promote.evaluate_gate(CLEAR), [])

    def test_each_blocking_condition(self):
        cases = {
            "activity": self.reading(nonzero={"collaboration_connections": 1}),
            "stale": self.reading(age=31),
            "unhealthy": self.reading(healthy=False),
            "invalid": self.reading(valid=False),
            "lesson within the hour": self.reading(windows=1),
            "single observation": {"observations": [CLEAR["observations"][0]], "lessonWindows": 0},
        }
        for name, document in cases.items():
            with self.subTest(name):
                self.assertNotEqual(promote.evaluate_gate(document), [])

    def test_unavailable_reader_blocks(self):
        with mock.patch.object(promote, "remote", side_effect=promote.PromotionError("ssh failed")):
            with self.assertRaisesRegex(promote.PromotionError, "reading unavailable"):
                promote.activity_gate("test")

    def test_gate_sql_fails_closed_on_unknown_windows_and_ignores_closed_in_progress(self):
        self.assertIn("status IS NULL", promote.GATE_SCRIPT)
        self.assertIn("access_extension_seconds IS NULL", promote.GATE_SCRIPT)
        self.assertIn("interval '60 minutes'", promote.GATE_SCRIPT)
        self.assertNotIn("IN_PROGRESS", promote.GATE_SCRIPT)


class KubectlWrapperTest(unittest.TestCase):
    def test_wrapper_quotes_arguments_and_passes_stdin(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake_bin = pathlib.Path(tmp) / "fake"
            fake_bin.mkdir()
            (fake_bin / "ssh").write_text("#!/bin/sh\nfor last; do :; done\nprintf '%s\\n' \"$last\"\ncat\n")
            (fake_bin / "ssh").chmod(0o755)
            wrapper = promote.write_kubectl_wrapper(pathlib.Path(tmp) / "bin")
            env = dict(os.environ, PATH=f"{fake_bin}:{os.environ['PATH']}")
            result = subprocess.run([str(wrapper), "-n", "playsay-prod", "patch", "x", "-p", '{"a": "b c"}', "it's"],
                                    input="manifest-body", capture_output=True, text=True, env=env, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        remote_command, body = result.stdout.split("\n", 1)
        self.assertEqual(shlex.split(remote_command),
                         ["sudo", "kubectl", "-n", "playsay-prod", "patch", "x", "-p", '{"a": "b c"}', "it's"])
        self.assertEqual(body, "manifest-body")


class HygieneTest(unittest.TestCase):
    def test_script_never_reads_secrets_or_edits_current_release(self):
        text = SCRIPT.read_text()
        self.assertNotRegex(text, r"get secret|base64 -d|PGPASSWORD|PLAYSAY_DB_PASSWORD")
        self.assertNotRegex(text, r"write_text\([^)]*current-release|current-release\.txt\"\s*,\s*\"w")
        self.assertIn("PLAYSAY_PRODUCTION_PROMOTION_CONFIRM", text)

    def test_parse_candidate_and_digest(self):
        parsed = promote.parse_candidate(CANDIDATE_YAML)
        self.assertEqual(parsed["status"], "ready")
        self.assertEqual(parsed["affectedTargets"], ["api-gateway", "vocabulary-service", "web-app", "keyboard-app"])
        self.assertEqual(promote.image_digest(VALUES.format(digest=DIGESTS["web-app"])), DIGESTS["web-app"])
        with self.assertRaises(promote.PromotionError):
            promote.image_digest("image:\n  tag: latest\n")

    def test_invalid_release_name_is_rejected(self):
        result = subprocess.run([sys.executable, "-I", str(SCRIPT), "--check", "release/1.2.3", "--platform-repo", "."],
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
