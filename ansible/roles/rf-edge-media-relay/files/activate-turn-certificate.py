#!/usr/bin/python3
"""Activate the renewed certificate on the existing Selectel production coturn."""
import argparse
import contextlib
import ctypes
import fcntl
import grp
import hashlib
import os
from pathlib import Path
import re
import signal
import socket
import ssl
import stat
import subprocess
import tempfile
import time

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization

NAME = "turn.honeyschool.ru"
ADDRESS = "94.102.89.213"
TLS_PORT = 5349
CONTROL = {3478, TLS_PORT}
RELAY_MIN, RELAY_MAX = 49152, 49251
LIVE = Path("/etc/letsencrypt/live") / NAME
RUNTIME = Path("/etc/coturn/certificates")
STATE = Path("/var/lib/honeyschool/coturn-certificate")
MARKER = Path("/run/playsay-rf-edge-media-relay-certificate-reload-required")
BOOT = Path("/proc/sys/kernel/random/boot_id")
CONFIG = Path("/etc/turnserver.conf")
FILES = ("fullchain.pem", "privkey.pem")


class Deferred(Exception):
    """A bounded reason safe to publish in the journal."""


def command(args, *, data=None):
    return subprocess.run(args, input=data, capture_output=True, check=True, timeout=8).stdout


def persisted(path):
    return path.read_text().strip() if path.exists() else ""


def atomic_record(path, value):
    if persisted(path) == value:
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as staged:
        staged.write((value + "\n").encode())
        staged.flush()
        os.fsync(staged.fileno())
    os.replace(staged.name, path)


def verified_pair(chain, key):
    leaf = x509.load_pem_x509_certificate(chain)
    public = leaf.public_key()
    private = serialization.load_pem_private_key(key, password=None)
    fmt = (serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    if public.public_bytes(*fmt) != private.public_key().public_bytes(*fmt):
        raise Deferred("certificate-key-mismatch")
    command(["openssl", "verify", "-purpose", "sslserver", "-verify_hostname", NAME,
             "-untrusted", str(LIVE / FILES[0]), str(LIVE / FILES[0])])
    command(["openssl", "x509", "-checkend", "604800", "-noout"], data=chain)
    return leaf.fingerprint(hashes.SHA256()).hex()


def install_pair(chain, key):
    # One directory exchange publishes both files to readers and survives an
    # interruption between writes. Refuse to replace an expanded runtime layout.
    if RUNTIME.is_symlink() or not RUNTIME.is_dir():
        raise Deferred("unexpected-runtime-directory")
    if any(p.name not in FILES or not stat.S_ISREG(p.lstat().st_mode) for p in RUNTIME.iterdir()):
        raise Deferred("unexpected-runtime-directory")
    if all((RUNTIME / f).is_file() and (RUNTIME / f).read_bytes() == b for f, b in zip(FILES, (chain, key))):
        return
    group = grp.getgrnam("turnserver").gr_gid
    with tempfile.TemporaryDirectory(prefix=".turn-cert-", dir=RUNTIME.parent) as temp:
        stage = Path(temp)
        for filename, content in zip(FILES, (chain, key)):
            with (stage / filename).open("xb") as f:
                os.fchmod(f.fileno(), 0o640)
                os.fchown(f.fileno(), 0, group)
                f.write(content)
                f.flush()
                os.fsync(f.fileno())
        os.chown(stage, 0, group)
        stage.chmod(0o750)
        # Linux renameat2(AT_FDCWD, stage, AT_FDCWD, runtime, RENAME_EXCHANGE).
        libc = ctypes.CDLL(None, use_errno=True)
        if libc.renameat2(-100, os.fsencode(stage), -100, os.fsencode(RUNTIME), 2):
            raise OSError(ctypes.get_errno(), "runtime directory exchange failed")
        with contextlib.ExitStack() as stack:
            for path in (RUNTIME, RUNTIME.parent):
                fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
                stack.callback(os.close, fd)
                os.fsync(fd)


def main_pid():
    props = command(["systemctl", "show", "coturn.service", "-p", "MainPID", "-p", "ActiveState"]).decode()
    fields = dict(line.split("=", 1) for line in props.splitlines())
    pid = int(fields["MainPID"])
    if fields["ActiveState"] != "active" or pid <= 1 or os.readlink(f"/proc/{pid}/exe") != "/usr/bin/turnserver":
        raise Deferred("production-process-unknown")
    return pid


def validate_config():
    expected = {"listening-port": "3478", "tls-listening-port": str(TLS_PORT),
                "min-port": str(RELAY_MIN), "max-port": str(RELAY_MAX),
                "listening-ip": ADDRESS, "relay-ip": ADDRESS,
                "cert": str(RUNTIME / FILES[0]), "pkey": str(RUNTIME / FILES[1])}
    text = CONFIG.read_text()
    for key, value in expected.items():
        if re.findall(r"(?m)^\s*" + key + r"\s*=\s*(\S+)\s*$", text) != [value]:
            raise Deferred("unexpected-production-configuration")
    if re.search(r"(?m)^\s*(aux-server|alt-listening-port|alt-tls-listening-port)\s*=", text):
        raise Deferred("unexpected-control-ports")


def idle(rows, pid):
    listeners = set()
    for line in rows.splitlines():
        fields = line.split()
        if len(fields) < 6:
            raise Deferred("socket-observation-invalid")
        proto, state, recv, send, local, peer = fields[:6]
        interface, port_text = local.rsplit(":", 1)
        port = int(port_text)
        if RELAY_MIN <= port <= RELAY_MAX:
            return False
        if port not in CONTROL:
            continue
        if state == "TIME-WAIT" and not int(recv) and not int(send):
            continue
        if {int(p) for p in re.findall(r"pid=(\d+)", line)} != {pid}:
            raise Deferred("control-socket-owner-unknown")
        if int(recv) or (state != "LISTEN" and int(send)):
            return False
        if (proto, state) not in (("tcp", "LISTEN"), ("udp", "UNCONN")):
            return False
        if interface != ADDRESS:
            raise Deferred("control-listener-address-unknown")
        listeners.add((proto, port))
    if not {("udp", 3478), ("tcp", 3478), ("tcp", TLS_PORT)} <= listeners:
        raise Deferred("control-listeners-missing")
    return True


def reload_if_idle():
    validate_config()
    pid = main_pid()
    fd = os.pidfd_open(pid)
    try:
        mask = re.search(r"(?m)^SigCgt:\s*([0-9a-f]+)$", Path(f"/proc/{pid}/status").read_text())
        if not mask or not int(mask[1], 16) & (1 << (signal.SIGUSR2 - 1)):
            raise Deferred("hot-reload-unavailable")
        rows = command(["ss", "-H", "-a", "-t", "-u", "-n", "-p"]).decode()
        if not idle(rows, pid):
            return False
        if main_pid() != pid:
            raise Deferred("production-process-changed")
        signal.pidfd_send_signal(fd, signal.SIGUSR2)
        return True
    finally:
        os.close(fd)


def served():
    with socket.create_connection((ADDRESS, TLS_PORT), timeout=3) as raw:
        with ssl.create_default_context().wrap_socket(raw, server_hostname=NAME) as tls:
            return hashlib.sha256(tls.getpeercert(binary_form=True)).hexdigest()


def matches(leaf):
    try:
        return served() == leaf
    except ssl.SSLCertVerificationError:
        # An expired old certificate must be repairable.
        return False


def reconcile(queue_only=False):
    chainfile, keyfile = (LIVE / f for f in FILES)
    chain = chainfile.read_bytes()
    generation = hashlib.sha256(chain).hexdigest()
    stamp = BOOT.read_text().strip() + " " + generation
    pending, complete = STATE / "pending", STATE / "verified"
    if not MARKER.exists() and not pending.exists() and persisted(complete) == stamp:
        if (all((RUNTIME / f).is_file() for f in FILES)
                and (RUNTIME / FILES[0]).read_bytes() == chain
                and (RUNTIME / FILES[1]).read_bytes() == keyfile.read_bytes()):
            return "current"
    atomic_record(pending, generation)
    if not MARKER.exists():
        MARKER.touch(mode=0o600)
    key = keyfile.read_bytes()
    leaf = verified_pair(chain, key)
    if chainfile.read_bytes() != chain or keyfile.read_bytes() != key:
        raise Deferred("renewal-in-progress")
    install_pair(chain, key)
    if queue_only:
        return "queued"
    if not matches(leaf):
        # Let our own TLS preflight close before counting control sessions.
        time.sleep(0.3)
        if not reload_if_idle():
            return "busy"
        for _ in range(6):
            time.sleep(0.5)
            if matches(leaf):
                break
        else:
            raise Deferred("served-certificate-mismatch")
    if chainfile.read_bytes() != chain or keyfile.read_bytes() != key or persisted(pending) != generation:
        raise Deferred("renewal-in-progress")
    atomic_record(complete, stamp)
    MARKER.unlink(missing_ok=True)
    pending.unlink(missing_ok=True)
    return "verified"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", action="store_true")
    args = parser.parse_args()
    with (STATE / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        outcome = reconcile(args.queue)
    if outcome != "current":
        print("prod-turn-certificate", outcome)


if __name__ == "__main__":
    try:
        main()
    except Deferred as error:
        raise SystemExit("prod-turn-certificate deferred: " + str(error)) from None
    except (OSError, ValueError, LookupError, TypeError, AttributeError, subprocess.SubprocessError) as error:
        raise SystemExit("prod-turn-certificate deferred: " + type(error).__name__) from None
