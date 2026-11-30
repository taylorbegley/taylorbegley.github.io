"""Show the built pages on this computer only.

Run from the project folder:   python tools/serve.py
Then open http://localhost:4173 in a browser. Press Ctrl+C to stop.

Same as Python's built-in web server, except it tells the browser never
to keep old copies, so a rebuilt page always shows its latest version.
Nothing here is reachable from the internet (it listens on 127.0.0.1).
"""
from __future__ import annotations

import functools
import http.server
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = 4173


class FreshHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    handler = functools.partial(FreshHandler, directory=str(ROOT / "mockups"))
    with http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler) as server:
        print(f"Showing the site at http://localhost:{PORT}  (Ctrl+C to stop)")
        server.serve_forever()
