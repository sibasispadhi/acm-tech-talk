"""Tiny launcher: start http.server + open both dashboards in the browser.

Run from project root:
    .venv/bin/python dashboard/serve.py
"""

from __future__ import annotations

import http.server
import socketserver
import threading
import webbrowser
from pathlib import Path

PORT = 8765
ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(ROOT), **kw)

        def log_message(self, format, *args):
            pass  # quiet

    with socketserver.TCPServer(("127.0.0.1", PORT), Handler) as httpd:
        url_storm = f"http://127.0.0.1:{PORT}/dashboard/storm_shape.html"
        url_full  = f"http://127.0.0.1:{PORT}/dashboard/full_dashboard.html"
        print(f"Serving at http://127.0.0.1:{PORT}/")
        print(f"  storm-shape (slide 5) : {url_storm}")
        print(f"  full dashboard (16)   : {url_full}")
        threading.Timer(0.5, lambda: webbrowser.open(url_full)).start()
        threading.Timer(1.0, lambda: webbrowser.open(url_storm)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nbye.")


if __name__ == "__main__":
    main()
