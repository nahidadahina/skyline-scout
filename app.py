"""Skyline Scout web server — Python standard library only.

Run:  python3 app.py            (then open http://127.0.0.1:8765)
No third-party packages, no API keys, works fully offline at a booth.
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from analysis import analyze, facets, parse_csv

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
SAMPLE = ROOT / "data" / "sample_events.csv"
PORT = 8765

CONTENT_TYPES = {".html": "text/html; charset=utf-8",
                 ".css": "text/css; charset=utf-8",
                 ".js": "text/javascript; charset=utf-8"}


class Handler(BaseHTTPRequestHandler):
    """Serve the dashboard and the JSON analysis API."""

    # In-memory dataset; replaced when a coach uploads a CSV.
    events = parse_csv(SAMPLE.read_text(encoding="utf-8"))
    dataset_label = "Bundled synthetic sample (fictional teams/maps)"

    def log_message(self, *args):  # keep booth console clean
        pass

    def _json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 (http.server API)
        parsed = urlparse(self.path)
        if parsed.path == "/api/report":
            q = parse_qs(parsed.query)
            try:
                report = analyze(Handler.events,
                                 team=q.get("team", [""])[0],
                                 map_name=q.get("map", [""])[0],
                                 side=q.get("side", [""])[0],
                                 player=q.get("player", [""])[0],
                                 mode=q.get("mode", ["opponent"])[0],
                                 ability=q.get("ability", [""])[0])
            except ValueError as exc:
                self._json({"error": str(exc)}, 400)
                return
            report["dataset"] = Handler.dataset_label
            report["facets"] = facets(Handler.events)
            self._json(report)
            return
        name = "index.html" if parsed.path == "/" else parsed.path.lstrip("/")
        target = (STATIC / name).resolve()
        if STATIC not in target.parents or not target.is_file():
            self._json({"error": "not found"}, 404)
            return
        body = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type",
                         CONTENT_TYPES.get(target.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:  # noqa: N802
        if urlparse(self.path).path != "/api/upload":
            self._json({"error": "not found"}, 404)
            return
        length = int(self.headers.get("Content-Length", 0))
        if length <= 0 or length > 5_000_000:
            self._json({"error": "CSV must be between 1 byte and 5 MB"}, 400)
            return
        try:
            events = parse_csv(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as exc:
            self._json({"error": str(exc)}, 400)
            return
        Handler.events = events
        Handler.dataset_label = "Coach-uploaded CSV"
        self._json({"ok": True, "events": len(events), "facets": facets(events)})


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Skyline Scout running at http://127.0.0.1:{PORT}  (Ctrl+C to stop)")
    server.serve_forever()


if __name__ == "__main__":
    main()
