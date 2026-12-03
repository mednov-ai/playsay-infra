"""Regression checks for the production-only Selectel coturn certificate owner."""
import contextlib
import hashlib
import importlib.util
import os
from pathlib import Path
import shutil
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
ROLE = ROOT / "ansible/roles/rf-edge-media-relay"
spec = importlib.util.spec_from_file_location("activation", ROLE / "files/activate-turn-certificate.py")
activation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(activation)


def row(proto, state, port, recv=0, send=0, pid=42):
    return f'{proto} {state} {recv} {send} {activation.ADDRESS}:{port} *:* users:(("turnserver",pid={pid},fd=4))'


class ActivityTests(unittest.TestCase):
    def setUp(self):
        self.rows = [row("udp", "UNCONN", 3478), row("tcp", "LISTEN", 3478, send=128),
                     row("tcp", "LISTEN", 5349, send=128)]

    def test_idle_and_dev_independence(self):
        self.assertTrue(activation.idle("\n".join(self.rows + [row("tcp", "ESTAB", 5350, pid=13)]), 42))

    def test_busy(self):
        for extra in (row("udp", "UNCONN", 49152), row("tcp", "LISTEN", 49251),
                      row("tcp", "ESTAB", 5349), row("tcp", "SYN-RECV", 3478),
                      row("udp", "UNCONN", 3478, recv=8), row("tcp", "LISTEN", 5349, recv=1)):
            with self.subTest(extra=extra):
                self.assertFalse(activation.idle("\n".join(self.rows + [extra]), 42))

    def test_incomplete_or_wrong_owner(self):
        for lines in ([], self.rows[:1], self.rows + ["unparseable"],
                      self.rows + [row("tcp", "LISTEN", 5349, pid=62)]):
            with self.assertRaises(activation.Deferred):
                activation.idle("\n".join(lines), 42)

    def test_hook_ignores_global_and_dev_renewals(self):
        path = ROLE / "templates/certificate-renewal-hook.sh.j2"
        for lineage in ("", "/etc/letsencrypt/live/dev.turn.honeyschool.ru", "/etc/letsencrypt/live/ops.honey.school"):
            subprocess.run(["sh", str(path)], env={"RENEWED_LINEAGE": lineage}, check=True)


class RetryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        for d in ["state", "live", "runtime"]:
            (root / d).mkdir()
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.multiple(activation, STATE=root/"state", LIVE=root/"live",
                                               RUNTIME=root/"runtime", MARKER=root/"marker", BOOT=root/"boot"))
        activation.BOOT.write_text("boot")
        for f in activation.FILES:
            (activation.LIVE / f).write_bytes(b"fixture")
            (activation.RUNTIME / f).write_bytes(b"fixture")
        self.stack.enter_context(patch.object(activation, "verified_pair", return_value="leaf"))
        self.stack.enter_context(patch.object(activation, "install_pair"))
        self.stack.enter_context(patch.object(activation.time, "sleep"))

    def test_deferred_then_verified_after_delayed_signal(self):
        with patch.object(activation, "served", side_effect=ssl.SSLCertVerificationError()), \
             patch.object(activation, "reload_if_idle", return_value=False):
            self.assertEqual(activation.reconcile(), "busy")
        self.assertTrue(activation.MARKER.exists())
        activation.MARKER.unlink()  # /run was reset
        with patch.object(activation, "served", side_effect=["old", "old", "leaf"]), \
             patch.object(activation, "reload_if_idle", return_value=True) as send:
            self.assertEqual(activation.reconcile(), "verified")
            send.assert_called_once()
            self.assertEqual(activation.reconcile(), "current")
        self.assertFalse((activation.STATE / "pending").exists())

    def test_reboot_rechecks_verified_generation_and_repairs_missing_marker(self):
        with patch.object(activation, "served", return_value="leaf") as peer:
            self.assertEqual(activation.reconcile(), "verified")
            self.assertEqual(activation.reconcile(), "current")
            activation.BOOT.write_text("new-boot")
            self.assertEqual(activation.reconcile(), "verified")
            self.assertEqual(peer.call_count, 2)

    def test_two_queued_generations_keep_the_latest(self):
        for content in (b"first", b"second"):
            (activation.LIVE / activation.FILES[0]).write_bytes(content)
            self.assertEqual(activation.reconcile(queue_only=True), "queued")
        self.assertEqual((activation.STATE / "pending").read_text().strip(),
                         hashlib.sha256(b"second").hexdigest())
        self.assertTrue(activation.MARKER.exists())

    def test_failure_or_supersession_preserves_pending(self):
        def supersede():
            (activation.LIVE / activation.FILES[0]).write_bytes(b"newer")
            return "leaf"
        with patch.object(activation, "served", side_effect=supersede), self.assertRaises(activation.Deferred):
            activation.reconcile()
        with patch.object(activation, "served", return_value="previous"), \
             patch.object(activation, "reload_if_idle", return_value=True), self.assertRaises(activation.Deferred):
            activation.reconcile()
        self.assertTrue(activation.MARKER.exists())
        self.assertTrue((activation.STATE / "pending").exists())

    def test_inaccessible_probe_does_not_signal(self):
        with patch.object(activation, "served", side_effect=ConnectionRefusedError()), \
             patch.object(activation, "reload_if_idle") as send, self.assertRaises(ConnectionRefusedError):
            activation.reconcile()
        send.assert_not_called()
        self.assertTrue(activation.MARKER.exists())

    def test_pid_change_never_signals_replacement(self):
        if not hasattr(os, "pidfd_open"):
            self.skipTest("Linux pidfd")
        pid = os.getpid()
        with patch.object(activation, "validate_config"), patch.object(activation, "main_pid", side_effect=[pid, pid+1]), \
             patch.object(activation, "idle", return_value=True), patch.object(activation, "command", return_value=b""), \
             patch.object(activation.signal, "pidfd_send_signal") as send, patch.object(Path, "read_text", return_value="SigCgt: 00000800"):
            with self.assertRaises(activation.Deferred):
                activation.reload_if_idle()
            send.assert_not_called()


@unittest.skipUnless(sys.platform == "linux" and os.geteuid() == 0 and os.environ.get("TURN_CERTIFICATE_FIXTURE") == "1",
                     "run in disposable Linux certificate test runner with coturn installed")
class LinuxRelayTests(unittest.TestCase):
    def test_live_busy_idle_reload_and_key_mismatch(self):
        # All sockets belong to this local fixture, no route to the school is used.
        with tempfile.TemporaryDirectory() as temp, contextlib.ExitStack() as stack:
            root = Path(temp)
            live, runtime, state = [root / d for d in ("live", "runtime", "state")]
            for d in (live, runtime, state):
                d.mkdir()
            config, ca = root / "turn.conf", root / "ca.pem"
            def openssl(*args):
                subprocess.run(["openssl", *map(str, args)], cwd=root, capture_output=True, check=True)
            openssl("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", "ca.key", "-out", ca,
                    "-days", "30", "-subj", "/CN=fixture-CA")
            (root/"extensions").write_text("subjectAltName=DNS:"+activation.NAME+"\nextendedKeyUsage=serverAuth\n")
            for generation in ("old", "new"):
                openssl("req", "-new", "-newkey", "rsa:2048", "-nodes", "-keyout", generation+".key",
                        "-out", generation+".csr", "-subj", "/CN="+activation.NAME)
                openssl("x509", "-req", "-in", generation+".csr", "-CA", ca, "-CAkey", "ca.key",
                        "-CAcreateserial", "-extfile", "extensions", "-out", generation+".pem", "-days", "20")
            for directory, generation in ((live, "new"), (runtime, "old")):
                for name, suffix in zip(activation.FILES, (".pem",".key")):
                    shutil.copyfile(root/(generation+suffix), directory/name)
            stack.enter_context(patch.dict(os.environ, SSL_CERT_FILE=str(ca)))
            stack.enter_context(patch.multiple(activation, STATE=state, LIVE=live, RUNTIME=runtime,
                                               MARKER=root/"marker", CONFIG=config, ADDRESS="127.0.0.1"))
            config.write_text(f"listening-ip=127.0.0.1\nrelay-ip=127.0.0.1\nlistening-port=3478\ntls-listening-port=5349\n"
                              f"min-port=49152\nmax-port=49251\ncert={runtime}/fullchain.pem\npkey={runtime}/privkey.pem\n"
                              f"realm=fixture\nno-cli\nno-dtls\nlt-cred-mech\nuser=local:test\nlog-file=stdout\npidfile={root}/pid\n")
            with self.assertRaises(activation.Deferred):
                activation.verified_pair((live/"fullchain.pem").read_bytes(), (runtime/"privkey.pem").read_bytes())
            relay = subprocess.Popen(["turnserver","-c",str(config)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            def cleanup():
                relay.terminate()
                relay.wait(timeout=10)
            stack.callback(cleanup)
            for attempt in range(50):
                try:
                    original = activation.served()
                    break
                except OSError:
                    if relay.poll() is not None or attempt == 49: raise
                    time.sleep(.1)
            stack.enter_context(patch.object(activation, "main_pid", return_value=relay.pid))
            self.assertEqual(activation.reconcile(queue_only=True), "queued")
            with socket.create_connection(("127.0.0.1",5349)) as tcp, \
                 ssl.create_default_context().wrap_socket(tcp,server_hostname=activation.NAME):
                self.assertEqual(activation.reconcile(), "busy")
                self.assertEqual(activation.served(), original)
            for attempt in range(12):
                result = activation.reconcile()
                if result == "verified": break
                time.sleep(.2)
            self.assertEqual(result, "verified")
            expected = hashlib.sha256(ssl.PEM_cert_to_DER_cert((live/"fullchain.pem").read_text())).hexdigest()
            self.assertEqual(activation.served(), expected)
            self.assertIsNone(relay.poll())
            self.assertEqual(activation.reconcile(), "current")


if __name__ == "__main__":
    unittest.main()
