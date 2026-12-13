#!/usr/bin/env python3
"""Minimal zero-dependency live-reload static server for local development."""

import http.server
import os
import socketserver
import threading
import time

HOST = "127.0.0.1"
PORT = 8000
WATCH_EXTS = {".html", ".css", ".js", ".md"}

RELOAD_SNIPPET = b"""
<script>
(function () {
  var es = new EventSource("/__reload");
  es.onmessage = function (e) {
    if (e.data === "reload") location.reload();
  };
})();
</script>
</body>"""


class Watcher:
    def __init__(self, root="."):
        self.root = root
        self.version = 0
        self.cond = threading.Condition()
        self._mtimes = self._scan()

    def _scan(self):
        snap = {}
        for dirpath, dirnames, filenames in os.walk(self.root):
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]
            for name in filenames:
                if os.path.splitext(name)[1] in WATCH_EXTS:
                    path = os.path.join(dirpath, name)
                    try:
                        snap[path] = os.path.getmtime(path)
                    except OSError:
                        pass
        return snap

    def run(self):
        while True:
            time.sleep(0.3)
            now = self._scan()
            if now != self._mtimes:
                changed_paths = [
                    p for p in set(now) | set(self._mtimes) if now.get(p) != self._mtimes.get(p)
                ]
                if any(p.endswith(".md") for p in changed_paths):
                    try:
                        import build
                        build.build_all()
                        now = self._scan()
                    except Exception as exc:
                        print(f"[build.py error] {exc}", flush=True)
                self._mtimes = now
                with self.cond:
                    self.version += 1
                    self.cond.notify_all()


watcher = Watcher(".")


class LiveReloadHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/__reload":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            seen = watcher.version
            try:
                while True:
                    with watcher.cond:
                        watcher.cond.wait_for(lambda: watcher.version != seen, timeout=15)
                        changed = watcher.version != seen
                        seen = watcher.version
                    if changed:
                        self.wfile.write(b"data: reload\n\n")
                    else:
                        self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, OSError):
                return

        path = self.translate_path(self.path)
        if os.path.isdir(path):
            index = os.path.join(path, "index.html")
            if os.path.exists(index):
                path = index

        if os.path.isfile(path) and path.endswith(".html"):
            with open(path, "rb") as f:
                body = f.read()
            if b"</body>" in body:
                body = body.replace(b"</body>", RELOAD_SNIPPET, 1)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    t = threading.Thread(target=watcher.run, daemon=True)
    t.start()
    with ThreadingHTTPServer((HOST, PORT), LiveReloadHandler) as httpd:
        print(f"Live-reload server running at http://{HOST}:{PORT}/", flush=True)
        httpd.serve_forever()
