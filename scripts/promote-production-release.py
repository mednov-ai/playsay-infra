#!/usr/bin/env python3
"""Lesson-safe production promotion of a ready numeric release.

  --check release/NN.NNN.NN   read-only: candidate, current release, plan, activity
  --apply release/NN.NNN.NN   requires PLAYSAY_PRODUCTION_PROMOTION_CONFIRM=PROMOTE:<release>

Apply order: activity gate, protected backup and isolated restore, schema
convergence for the exact platform release, activity gate, production root switch,
server applications, client applications (each group behind its own activity gate),
running-digest verification and the anonymous origin smoke. Any failed step stops
before the next production change. The script never edits current-release.txt,
never applies migrations and never prints credentials. Run it with `python3 -I`
from a clean playsay-infra checkout on the operator workstation.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import shlex
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
RELEASE_RE = re.compile(r"^release/[0-9]{2}\.[0-9]{3}\.[0-9]{2}$")
CLIENT_APPS = ("web-app", "keyboard-app")
ROOT_APP = "playsay-prod-root"
READER = "/usr/local/sbin/honey-school-maintenance-guest-read"
SSH_IDENTITY = os.environ.get("PLAYSAY_PROD_SSH_IDENTITY", str(pathlib.Path.home() / ".ssh/play_and_say_vps_ed25519"))
SSH_JUMP = os.environ.get("PLAYSAY_PROD_SSH_JUMP", "root@65.109.55.110")
SSH_TARGET = os.environ.get("PLAYSAY_PROD_SSH_TARGET", "playsay@10.60.0.20")
GATE_INTERVAL_SECONDS = 10
GATE_MAX_AGE_SECONDS = 30
SYNC_TIMEOUT_SECONDS = 600

# Runs on the production guest. Prints one JSON document with two reader
# observations and an independent count of lesson windows in the next hour.
GATE_SCRIPT = r"""
import json, subprocess, time
def read():
    data = json.loads(subprocess.check_output(["sudo", "-n", "%(reader)s"], text=True, timeout=40))
    counts = data.get("counts") or {}
    return {"healthy": data.get("healthy") is True,
            "age": round(time.time() - float(data.get("observed_at", 0)), 1),
            "nonzero": {k: v for k, v in counts.items() if v != 0},
            "valid": bool(counts) and all(isinstance(v, int) for v in counts.values())}
first = read()
time.sleep(%(interval)d)
second = read()
primary = subprocess.check_output(["sudo", "kubectl", "-n", "playsay-data", "get", "cluster", "playsay-postgres",
                                   "-o", "jsonpath={.status.currentPrimary}"], text=True, timeout=30).strip()
sql = ("SELECT count(*) FROM lesson WHERE status IS NULL OR (status <> 'CANCELLED' AND ("
       "scheduled_start IS NULL OR scheduled_end IS NULL OR access_extension_seconds IS NULL OR "
       "(scheduled_start <= now() + interval '60 minutes' AND "
       "scheduled_end + make_interval(secs => access_extension_seconds) + interval '10 minutes' > now())))")
windows = int(subprocess.check_output(["sudo", "kubectl", "-n", "playsay-data", "exec", primary, "-c", "postgres", "--",
                                       "psql", "-U", "postgres", "-d", "playsay", "-Atqc", sql], text=True, timeout=30).strip())
print(json.dumps({"observations": [first, second], "lessonWindows": windows}))
""" % {"reader": READER, "interval": GATE_INTERVAL_SECONDS}


class PromotionError(RuntimeError):
    pass


def now_iso():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(message):
    print(f"[{now_iso()}] {message}", flush=True)


# ---------------------------------------------------------------- remote access

def ssh_command():
    proxy = f"ssh -i {shlex.quote(SSH_IDENTITY)} -o IdentitiesOnly=yes -o LogLevel=ERROR -W %h:%p {SSH_JUMP}"
    return ["ssh", "-i", SSH_IDENTITY, "-o", "IdentitiesOnly=yes", "-o", "ConnectTimeout=15", "-o", "LogLevel=ERROR",
            "-o", f"ProxyCommand={proxy}", SSH_TARGET]


def remote(command, stdin=None, timeout=900):
    result = subprocess.run(ssh_command() + [command], input=stdin, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        raise PromotionError(f"remote command failed ({result.returncode}): {command.split()[0:3]} {result.stderr.strip()[-400:]}")
    return result.stdout


def kubectl(*args, stdin=None, timeout=120):
    return remote("sudo kubectl " + shlex.join(args), stdin=stdin, timeout=timeout)


def kubectl_json(*args):
    return json.loads(kubectl(*args, "-o", "json"))


# ---------------------------------------------------------------- git helpers

def git(*args, cwd=ROOT, timeout=120):
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        raise PromotionError(f"git {' '.join(args[:3])} failed: {result.stderr.strip()[-300:]}")
    return result.stdout


def remote_head(repo, branch):
    out = git("ls-remote", "origin", f"refs/heads/{branch}", cwd=repo).split()
    if not out:
        raise PromotionError(f"{branch} does not exist on origin of {repo}")
    return out[0]


# ---------------------------------------------------------------- candidate

def parse_candidate(text):
    fields = {}
    targets = []
    in_targets = False
    for line in text.splitlines():
        if re.match(r"^affectedTargets:\s*$", line):
            in_targets = True
            continue
        if in_targets and re.match(r"^\s+-\s+", line):
            targets.append(line.split("-", 1)[1].strip().strip('"'))
            continue
        in_targets = False
        match = re.match(r'^([A-Za-z]+):\s*"?([^"]*)"?\s*$', line)
        if match:
            fields[match.group(1)] = match.group(2)
    fields["affectedTargets"] = targets
    return fields


def image_digest(values_text):
    match = re.search(r'^\s*digest:\s*"?(sha256:[0-9a-f]{64})"?\s*$', values_text, re.M)
    if not match:
        raise PromotionError("values-prod.yaml has no immutable sha256 digest")
    return match.group(1)


def load_candidate(release, platform_repo):
    infra_head = remote_head(ROOT, release)
    develop_head = remote_head(ROOT, "develop")
    git("fetch", "--quiet", "origin", f"refs/heads/{release}", "refs/heads/develop")
    candidate = parse_candidate(git("show", f"{infra_head}:argocd-apps/prod/release-candidate.yaml"))
    current = git("show", f"{develop_head}:argocd-apps/prod/current-release.txt").strip()
    platform_head = remote_head(platform_repo, release)
    problems = []
    if candidate.get("status") != "ready":
        problems.append(f"candidate status is {candidate.get('status')!r}, not 'ready'")
    if candidate.get("releaseBranch") != release:
        problems.append(f"candidate is for {candidate.get('releaseBranch')!r}")
    if candidate.get("platformCommit") != platform_head:
        problems.append(f"candidate platform commit {candidate.get('platformCommit', '')[:12]} differs from "
                        f"{release} HEAD {platform_head[:12]}")
    if candidate.get("baseRelease") != current:
        problems.append(f"candidate base {candidate.get('baseRelease')!r} is not the current release {current!r}")
    if not candidate["affectedTargets"]:
        problems.append("candidate lists no affected targets")
    digests = {}
    for target in candidate["affectedTargets"]:
        if not re.fullmatch(r"[a-z0-9-]+", target):
            problems.append(f"unexpected target name {target!r}")
            continue
        digests[target] = image_digest(git("show", f"{infra_head}:helm-charts/{target}/values-prod.yaml"))
    if problems:
        raise PromotionError("candidate is not promotable: " + "; ".join(problems))
    return {"release": release, "infraRevision": infra_head, "platformCommit": platform_head,
            "currentRelease": current, "targets": candidate["affectedTargets"], "digests": digests}


def plan_groups(targets):
    server = [t for t in targets if t not in CLIENT_APPS]
    client = [t for t in targets if t in CLIENT_APPS]
    return [group for group in (server, client) if group]


# ---------------------------------------------------------------- activity gate

def evaluate_gate(document):
    reasons = []
    observations = document.get("observations") or []
    if len(observations) != 2:
        reasons.append("two reader observations are required")
    for index, observation in enumerate(observations, 1):
        if not observation.get("healthy"):
            reasons.append(f"observation {index}: reader not healthy")
        if not observation.get("valid"):
            reasons.append(f"observation {index}: counters missing or invalid")
        age = observation.get("age")
        if not isinstance(age, (int, float)) or not 0 <= age <= GATE_MAX_AGE_SECONDS:
            reasons.append(f"observation {index}: stale reading ({age}s)")
        if observation.get("nonzero"):
            reasons.append(f"observation {index}: activity {observation['nonzero']}")
    if document.get("lessonWindows") != 0:
        reasons.append(f"{document.get('lessonWindows')} lesson window(s) open or within the hour")
    return reasons


def activity_gate(label):
    try:
        document = json.loads(remote("python3 -I -", stdin=GATE_SCRIPT, timeout=120))
    except (PromotionError, ValueError) as error:
        raise PromotionError(f"activity gate before {label}: reading unavailable ({error})") from None
    reasons = evaluate_gate(document)
    if reasons:
        raise PromotionError(f"activity gate before {label} blocked: " + "; ".join(reasons))
    log(f"activity gate before {label}: clear")


# ---------------------------------------------------------------- argocd

def application(name):
    return kubectl_json("-n", "argocd", "get", "application", name)


def sync_state(app):
    status = app.get("status", {})
    return (status.get("sync", {}).get("status"), status.get("health", {}).get("status"),
            status.get("operationState", {}).get("phase"), status.get("sync", {}).get("revision"))


def request_sync(name, release, target_revision=False):
    patch = {"operation": {"initiatedBy": {"username": "release-operator"}, "sync": {"revision": release}}}
    if target_revision:
        patch["spec"] = {"source": {"targetRevision": release}}
    kubectl("-n", "argocd", "patch", "application", name, "--type", "merge", "-p", json.dumps(patch))


def wait_synced(names, revision, sleep=time.sleep, clock=time.monotonic, timeout=SYNC_TIMEOUT_SECONDS):
    deadline = clock() + timeout
    pending = list(names)
    while pending:
        for name in list(pending):
            sync, health, phase, current = sync_state(application(name))
            if phase in ("Failed", "Error"):
                raise PromotionError(f"{name} sync {phase}")
            if (sync, health, phase, current) == ("Synced", "Healthy", "Succeeded", revision):
                log(f"{name}: Synced/Healthy at {revision[:8]}")
                pending.remove(name)
        if pending:
            if clock() > deadline:
                raise PromotionError(f"timed out waiting for {', '.join(pending)} to become Synced/Healthy")
            sleep(5)


def verify_runtime(candidate):
    problems = []
    apps = kubectl_json("-n", "argocd", "get", "applications")["items"]
    for app in apps:
        name = app["metadata"]["name"]
        sync, health, _, revision = sync_state(app)
        if app["spec"]["source"].get("targetRevision") != candidate["release"]:
            problems.append(f"{name} targets {app['spec']['source'].get('targetRevision')}")
        if (sync, health) != ("Synced", "Healthy") or revision != candidate["infraRevision"]:
            problems.append(f"{name} is {sync}/{health} at {str(revision)[:8]}")
    namespaces = {app["metadata"]["name"]: app["spec"].get("destination", {}).get("namespace", "playsay-prod")
                  for app in apps}
    for target, digest in candidate["digests"].items():
        pods = [pod for pod in kubectl_json("-n", namespaces.get(target, "playsay-prod"), "get", "pods")["items"]
                if pod["metadata"].get("labels", {}).get("app.kubernetes.io/name") == target
                and not pod["metadata"].get("deletionTimestamp")]
        if not pods:
            problems.append(f"{target}: no running pod")
        for pod in pods:
            statuses = pod["status"].get("containerStatuses", [])
            if not any(digest in status.get("imageID", "") for status in statuses):
                problems.append(f"{target}: pod {pod['metadata']['name']} does not run {digest[:19]}")
            if not statuses or not all(status.get("ready") for status in statuses):
                problems.append(f"{target}: pod {pod['metadata']['name']} not ready")
            if any(status.get("restartCount", 0) for status in statuses):
                problems.append(f"{target}: pod {pod['metadata']['name']} restarted")
    if problems:
        raise PromotionError("runtime verification failed: " + "; ".join(problems))
    log(f"all {len(apps)} applications Synced/Healthy; {len(candidate['digests'])} workloads run the candidate digests")


# ---------------------------------------------------------------- data gates

def backup_and_restore(candidate):
    infra = candidate["infraRevision"]
    output = remote("sudo bash -s", stdin=git("show", f"{infra}:scripts/backup-prod-databases.sh"), timeout=1800)
    match = re.search(r"^backup=(/var/backups/playsay/stack-upgrade-prod-[0-9]{8}T[0-9]{6}Z)$", output, re.M)
    if not match or "checksums=ok" not in output:
        raise PromotionError("backup did not report a complete checksummed archive")
    log(f"backup {match.group(1)}")
    restore = remote(f"sudo bash -s -- {shlex.quote(match.group(1))}",
                     stdin=git("show", f"{infra}:scripts/verify-prod-backup-restore.sh"), timeout=1800)
    if "isolated_restore=ok" not in restore:
        raise PromotionError("isolated restore did not report success")
    log("isolated restore ok")
    return match.group(1)


def write_kubectl_wrapper(directory):
    """A local `kubectl` that runs `sudo kubectl` on the production guest; stdin passes through."""
    directory.mkdir(parents=True, exist_ok=True)
    wrapper = directory / "kubectl"
    wrapper.write_text(f"#!{sys.executable} -I\nimport os, shlex, sys\n"
                       f"command = {ssh_command()!r}\n"
                       "os.execvp('ssh', command + ['sudo kubectl ' + shlex.join(sys.argv[1:])])\n")
    wrapper.chmod(0o700)
    return wrapper


def schema_convergence(candidate, platform_repo):
    release = candidate["release"]
    work = pathlib.Path(tempfile.mkdtemp(prefix="promotion-schema-"))
    created_branch = False
    try:
        git("fetch", "--quiet", "origin", f"refs/heads/{release}", cwd=platform_repo)
        local = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"refs/heads/{release}"], cwd=platform_repo,
                               capture_output=True, text=True).stdout.strip()
        if local and local != candidate["platformCommit"]:
            raise PromotionError(f"local branch {release} in the platform checkout is at {local[:12]}, not the candidate")
        if not local:
            git("branch", release, candidate["platformCommit"], cwd=platform_repo)
            created_branch = True
        checkout = work / "platform"
        git("worktree", "add", "--detach", str(checkout), release, cwd=platform_repo)
        wrapper = write_kubectl_wrapper(work / "bin")
        env = dict(os.environ, PATH=f"{wrapper.parent}:{os.environ['PATH']}")
        result = subprocess.run(["sh", "scripts/ci/check-production-schema-convergence.sh", release], cwd=checkout,
                                env=env, capture_output=True, text=True, timeout=2400)
        summary = [line for line in result.stdout.splitlines()
                   if re.search(r"Schema check .* finished|schema-converged|Schema converged|pending", line)]
        for line in summary:
            log(f"schema: {line}")
        if result.returncode != 0:
            raise PromotionError("schema convergence blocked: " + result.stderr.strip()[-600:])
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(work / "platform")], cwd=platform_repo,
                       capture_output=True)
        if created_branch:
            subprocess.run(["git", "branch", "-D", release], cwd=platform_repo, capture_output=True)
        subprocess.run(["rm", "-rf", str(work)], capture_output=True)


def run_smoke(marker=None):
    command = [sys.executable, "-I", str(ROOT / "scripts/smoke-production-origins.py")]
    if marker:
        command += ["--marker", marker]
    result = subprocess.run(command, capture_output=True, text=True, timeout=600)
    for line in result.stdout.splitlines():
        if line.startswith(("FAIL", "SUMMARY")):
            log(f"smoke: {line}")
    if result.returncode != 0:
        raise PromotionError("origin smoke failed")


# ---------------------------------------------------------------- orchestration

class Report:
    def __init__(self, release):
        self.data = {"release": release, "startedAt": now_iso(), "steps": []}
        self.started = time.monotonic()

    def step(self, name, action):
        started = time.monotonic()
        entry = {"name": name, "startedAt": now_iso()}
        self.data["steps"].append(entry)
        log(f"step {name}")
        try:
            value = action()
            entry["result"] = "ok"
            return value
        except Exception as error:
            entry["result"] = "failed"
            entry["error"] = str(error)[:500]
            raise
        finally:
            entry["seconds"] = round(time.monotonic() - started, 1)

    def finish(self, path, outcome):
        self.data["outcome"] = outcome
        self.data["totalSeconds"] = round(time.monotonic() - self.started, 1)
        pathlib.Path(path).write_text(json.dumps(self.data, indent=2) + "\n")
        log(f"report {path}: {outcome} in {self.data['totalSeconds']}s")


def check(release, platform_repo, report):
    candidate = report.step("candidate", lambda: load_candidate(release, platform_repo))
    root = report.step("current root", lambda: application(ROOT_APP))
    current_target = root["spec"]["source"].get("targetRevision")
    if current_target != candidate["currentRelease"]:
        raise PromotionError(f"{ROOT_APP} targets {current_target}, but current-release.txt says {candidate['currentRelease']}")
    groups = plan_groups(candidate["targets"])
    log(f"plan: {candidate['currentRelease']} -> {release} at infra {candidate['infraRevision'][:8]}, "
        f"platform {candidate['platformCommit'][:8]}; sync order: " + " then ".join("+".join(g) for g in groups))
    report.step("activity gate", lambda: activity_gate("promotion (check only)"))
    report.data["candidate"] = {k: candidate[k] for k in ("infraRevision", "platformCommit", "currentRelease", "targets")}
    return candidate


def apply(release, platform_repo, report, marker=None):
    candidate = check(release, platform_repo, report)
    report.data["backup"] = report.step("backup and isolated restore", lambda: backup_and_restore(candidate))
    report.step("schema convergence", lambda: schema_convergence(candidate, platform_repo))
    report.step("activity gate before root", lambda: activity_gate("the root switch"))

    def switch_root():
        request_sync(ROOT_APP, release, target_revision=True)
        wait_synced([ROOT_APP], candidate["infraRevision"])
    report.step("root switch", switch_root)

    for group in plan_groups(candidate["targets"]):
        label = "+".join(group)
        report.step(f"activity gate before {label}", lambda label=label: activity_gate(label))

        def sync_group(group=group):
            for name in group:
                request_sync(name, release)
            wait_synced(group, candidate["infraRevision"])
        report.step(f"sync {label}", sync_group)
    report.step("runtime verification", lambda: verify_runtime(candidate))

    report.step("origin smoke", lambda: run_smoke(marker))
    log(f"promotion of {release} finished; record the release and update current-release.txt separately")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Lesson-safe production promotion of a ready numeric release.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", metavar="RELEASE")
    mode.add_argument("--apply", metavar="RELEASE")
    parser.add_argument("--platform-repo", required=True, help="clean playsay-platform checkout with origin access")
    parser.add_argument("--marker", help="text the new release must serve (passed to the origin smoke)")
    parser.add_argument("--report", help="timing report path (default promotion-<release>-<utc>.json)")
    args = parser.parse_args(argv)
    release = args.check or args.apply
    if not RELEASE_RE.match(release):
        parser.error("release must be release/NN.NNN.NN")
    if args.apply and os.environ.get("PLAYSAY_PRODUCTION_PROMOTION_CONFIRM") != f"PROMOTE:{release}":
        print(f"Set PLAYSAY_PRODUCTION_PROMOTION_CONFIRM=PROMOTE:{release} to authorize this exact promotion.",
              file=sys.stderr)
        return 2
    platform_repo = pathlib.Path(args.platform_repo).resolve()
    report_path = args.report or f"promotion-{release.replace('/', '-')}-{dt.datetime.now(dt.timezone.utc):%Y%m%dT%H%M%SZ}.json"
    report = Report(release)
    report.data["mode"] = "apply" if args.apply else "check"
    try:
        if args.apply:
            apply(release, platform_repo, report, args.marker)
        else:
            check(release, platform_repo, report)
    except (PromotionError, subprocess.TimeoutExpired) as error:
        log(f"STOPPED: {error}")
        report.finish(report_path, "stopped")
        return 1
    report.finish(report_path, "ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
