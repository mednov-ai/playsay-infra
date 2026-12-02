"""Exercise the anonymous production origin smoke against local fake origins."""

import http.server
import pathlib
import subprocess
import sys
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/smoke-production-origins.py"


def make_handler(entry="app-AAA.js", health="UP", protected_status=401, nested_marker=True):
    files = {
        "/": f'<html><script type="module" src="/assets/{entry}"></script>'
             '<link rel="stylesheet" href="/assets/app-AAA.css"></html>',
        f"/assets/{entry}": 'import("./LiveLesson-1.js");',
        "/assets/app-AAA.css": ".playsay-root{}",
        "/assets/LiveLesson-1.js": 'import("./Nested-2.js");',
        "/assets/Nested-2.js": "const t='vocabulary.inline.openAll';" if nested_marker else "const t='old';",
    }

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, status, body=b""):
            self.send_response(status)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/api/actuator/health":
                self._send(200, ('{"status":"%s"}' % health).encode())
            elif path in ("/api/users/me", "/api/vocabulary/overview", "/collab/ws"):
                self._send(protected_status)
            elif path in files:
                self._send(200, files[path].encode())
            else:
                self._send(404)

        def do_PATCH(self):
            self.rfile.read(int(self.headers.get("Content-Length", 0)))
            self._send(protected_status)

    return Handler


class FakeOrigin:
    def __init__(self, **kwargs):
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), make_handler(**kwargs))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()


def run(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True, timeout=60)


class SmokeProductionOriginsTest(unittest.TestCase):
    def test_healthy_origins_pass_and_find_nested_marker(self):
        with FakeOrigin() as first, FakeOrigin() as second, FakeOrigin() as key:
            result = run("--app-origin", first, "--app-origin", second, "--key-origin", key,
                         "--marker", "vocabulary.inline.openAll")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("in=assets/Nested-2.js", result.stdout)
        self.assertIn("PASS same entry bundle on every application origin", result.stdout)
        self.assertIn("SUMMARY ok failures=0", result.stdout)

    def test_different_entry_bundle_fails_and_names_both(self):
        with FakeOrigin() as first, FakeOrigin(entry="app-OLD.js") as second:
            result = run("--app-origin", first, "--app-origin", second, "--key-origin", first)
        self.assertNotEqual(result.returncode, 0)
        line = next(l for l in result.stdout.splitlines() if "same entry bundle" in l)
        self.assertTrue(line.startswith("FAIL"))
        self.assertIn("app-AAA.js", line)
        self.assertIn("app-OLD.js", line)

    def test_missing_marker_fails(self):
        with FakeOrigin(nested_marker=False) as origin:
            result = run("--app-origin", origin, "--key-origin", origin, "--marker", "vocabulary.inline.openAll")
        self.assertNotEqual(result.returncode, 0)
        self.assertRegex(result.stdout, r"FAIL 127\.0\.0\.1:\d+ marker")

    def test_open_protected_route_and_down_health_fail(self):
        with FakeOrigin(protected_status=200, health="DOWN") as origin:
            result = run("--app-origin", origin, "--key-origin", origin)
        self.assertNotEqual(result.returncode, 0)
        for name in ("api health", "anonymous profile", "anonymous vocabulary lesson edit",
                     "anonymous collaboration socket"):
            self.assertRegex(result.stdout, rf"FAIL 127\.0\.0\.1:\d+ {name}")

    def test_unreachable_origin_fails_without_traceback(self):
        result = run("--app-origin", "http://127.0.0.1:9", "--key-origin", "http://127.0.0.1:9")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unreachable", result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_output_never_contains_response_bodies(self):
        with FakeOrigin() as origin:
            result = run("--app-origin", origin, "--key-origin", origin)
        self.assertNotIn("import(", result.stdout)
        self.assertNotIn("<html>", result.stdout)


if __name__ == "__main__":
    unittest.main()
