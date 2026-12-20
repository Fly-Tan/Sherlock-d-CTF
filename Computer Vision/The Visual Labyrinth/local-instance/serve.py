#!/usr/bin/env python3
"""Serve the static snapshot locally."""
import http.server, socketserver, os, sys

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snapshot")
os.chdir(root)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

with socketserver.TCPServer(("", port), Quiet) as httpd:
    print(f"Serving {root}")
    print(f"Open http://localhost:{port}/<path>")
    httpd.serve_forever()
