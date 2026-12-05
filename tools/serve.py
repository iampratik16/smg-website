"""Dev server for the SMG site. Run: python3 tools/serve.py [port]

Plain `python3 -m http.server` lets the browser heuristically cache assets,
so edits to CSS/JS/images appear not to take effect — and a file overwritten
while the server is live can leave a truncated copy in the browser cache.
This sends no-store on everything. Development only.
"""
import functools, http.server, pathlib, socketserver, sys


class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, fmt, *args):  # keep the console readable
        if not args or str(args[1]).startswith(("2", "3")):
            return
        super().log_message(fmt, *args)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8912
    root = pathlib.Path(__file__).resolve().parent.parent
    handler = functools.partial(NoCache, directory=str(root))
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), handler) as srv:
        print(f"serving {root} at http://127.0.0.1:{port}/  (no-store)", flush=True)
        srv.serve_forever()
