"""Serves Code Files/Claude Build to this PC only and opens the simulator in the default browser.

    python simulator/serve.py            (or double-click Start_Simulator.bat)

Standard library only. It is a plain file server: all of the simulation runs in the browser tab.
The address is http://127.0.0.1:8765/simulator/ ; nothing is reachable from other computers.
"""
import http.server
import socketserver
import sys
import threading
import webbrowser
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PORT = 8765


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".woff2": "font/woff2", ".json": "application/json"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, format, *args):
        if len(args) > 1 and str(args[1]).startswith(("4", "5")):
            sys.stderr.write("%s  %s\n" % (args[1], args[0]))


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    address = "http://127.0.0.1:%d/simulator/index.html" % port
    try:
        server = Server(("127.0.0.1", port), partial(Handler, directory=str(ROOT)))
    except OSError as error:
        print("Port %d is in use (%s). The simulator may already be running: %s" % (port, error, address))
        webbrowser.open(address)
        return
    print("SHM node simulator: %s" % address)
    print("Close this window to stop it.")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.6, webbrowser.open, [address]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
