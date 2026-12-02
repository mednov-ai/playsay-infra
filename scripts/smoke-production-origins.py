#!/usr/bin/env python3
"""Anonymous post-promotion smoke for the production application and key origins.

Checks page status, API health, anonymous 401 boundaries, identical entry bundles
on every application origin and, optionally, a marker in any served asset reached
recursively from the page. Response bodies, cookies and tokens are never stored or
printed; each check prints one line and the script exits non-zero on any failure.
Run it with `python3 -I`.
"""
import argparse
import http.client
import json
import re
import sys
import time
import urllib.parse

DEFAULT_APP_ORIGINS = ("https://online.honey.school", "https://online.honeyschool.ru")
DEFAULT_KEY_ORIGINS = ("https://key.honey.school", "https://key.honeyschool.ru")
ZERO_UUID = "00000000-0000-0000-0000-000000000000"
ASSET_RE = re.compile(r'(?:assets/|\./)([\w.\-]+\.(?:js|css))')
ENTRY_RE = re.compile(r'/assets/(app-[\w\-]+\.js)')
PROTECTED = (
    ("profile", "GET", "/api/users/me", None),
    ("vocabulary overview", "GET", "/api/vocabulary/overview?lessonLimit=200", None),
    ("vocabulary lesson edit", "PATCH",
     f"/api/vocabulary/entries/{ZERO_UUID}?lessonId={ZERO_UUID}", b"{}"),
)
WS_HEADERS = {
    "Connection": "Upgrade", "Upgrade": "websocket", "Sec-WebSocket-Version": "13",
    "Sec-WebSocket-Key": "dGhlIHNhbXBsZSBub25jZQ==",
}


def request(origin, method, path, body=None, headers=None, timeout=20):
    """Return (status, body bytes). The body stays in memory only for inspection."""
    url = urllib.parse.urlsplit(origin)
    connection_type = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection
    connection = connection_type(url.hostname, url.port, timeout=timeout)
    try:
        send_headers = {"User-Agent": "honey-school-release-smoke", "Accept": "*/*"}
        if body is not None:
            send_headers["Content-Type"] = "application/json"
        send_headers.update(headers or {})
        connection.request(method, path, body=body, headers=send_headers)
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


class Smoke:
    def __init__(self):
        self.failures = 0

    def check(self, name, ok, detail=""):
        if not ok:
            self.failures += 1
        print(f"{'PASS' if ok else 'FAIL'} {name}{(' ' + detail) if detail else ''}", flush=True)
        return ok

    def guarded(self, name, action):
        try:
            return action()
        except (OSError, http.client.HTTPException) as error:
            self.check(name, False, f"unreachable: {type(error).__name__}")
            return None


def crawl_for_marker(origin, html, marker, max_files):
    pending = sorted({"assets/" + name for name in ASSET_RE.findall(html)})
    seen = set()
    while pending and len(seen) < max_files:
        path = pending.pop(0)
        if path in seen:
            continue
        seen.add(path)
        status, body = request(origin, "GET", "/" + path)
        if status != 200:
            continue
        text = body.decode("utf-8", "replace")
        if marker in text:
            return path, len(seen)
        for name in ASSET_RE.findall(text):
            if "assets/" + name not in seen:
                pending.append("assets/" + name)
    return None, len(seen)


def smoke_app_origin(smoke, origin, marker, max_files):
    host = urllib.parse.urlsplit(origin).netloc
    result = smoke.guarded(f"{host} page", lambda: request(origin, "GET", "/"))
    if result is None:
        return None
    status, body = result
    html = body.decode("utf-8", "replace")
    smoke.check(f"{host} page", status == 200, f"status={status}")
    entries = sorted(set(ENTRY_RE.findall(html)))
    entry = entries[0] if len(entries) == 1 else None
    smoke.check(f"{host} entry bundle", entry is not None, f"entry={entry or entries}")

    health = smoke.guarded(f"{host} api health", lambda: request(origin, "GET", "/api/actuator/health"))
    if health is not None:
        try:
            state = json.loads(health[1]).get("status")
        except ValueError:
            state = None
        smoke.check(f"{host} api health", health[0] == 200 and state == "UP", f"status={health[0]} state={state}")

    for name, method, path, payload in PROTECTED:
        answer = smoke.guarded(f"{host} anonymous {name}", lambda: request(origin, method, path, payload))
        if answer is not None:
            smoke.check(f"{host} anonymous {name}", answer[0] == 401, f"status={answer[0]}")
    socket = smoke.guarded(f"{host} anonymous collaboration socket",
                           lambda: request(origin, "GET", "/collab/ws", headers=WS_HEADERS))
    if socket is not None:
        smoke.check(f"{host} anonymous collaboration socket", socket[0] == 401, f"status={socket[0]}")

    if marker:
        found = smoke.guarded(f"{host} marker", lambda: crawl_for_marker(origin, html, marker, max_files))
        if found is not None:
            smoke.check(f"{host} marker", found[0] is not None, f"in={found[0]} files={found[1]}")
    return entry


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--app-origin", action="append", dest="app_origins")
    parser.add_argument("--key-origin", action="append", dest="key_origins")
    parser.add_argument("--marker", help="text that must appear in a served asset")
    parser.add_argument("--max-files", type=int, default=400)
    args = parser.parse_args(argv)
    app_origins = args.app_origins or list(DEFAULT_APP_ORIGINS)
    key_origins = args.key_origins if args.key_origins is not None else list(DEFAULT_KEY_ORIGINS)

    started = time.monotonic()
    smoke = Smoke()
    entries = {}
    for origin in app_origins:
        entries[urllib.parse.urlsplit(origin).netloc] = smoke_app_origin(smoke, origin, args.marker, args.max_files)
    if len(entries) > 1:
        values = set(entries.values())
        smoke.check("same entry bundle on every application origin", len(values) == 1 and None not in values,
                    " ".join(f"{host}={entry}" for host, entry in entries.items()))
    for origin in key_origins:
        host = urllib.parse.urlsplit(origin).netloc
        answer = smoke.guarded(f"{host} page", lambda: request(origin, "GET", "/"))
        if answer is not None:
            smoke.check(f"{host} page", answer[0] == 200, f"status={answer[0]}")
    elapsed = time.monotonic() - started
    print(f"SUMMARY {'ok' if smoke.failures == 0 else 'failed'} failures={smoke.failures} seconds={elapsed:.1f}")
    return 0 if smoke.failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
