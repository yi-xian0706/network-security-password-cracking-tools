#!/usr/bin/env python3
"""Minimal HTTP Basic Auth target used for the Hydra online dictionary demo.

This server binds to 127.0.0.1 only and accepts a single local test account.
It exists solely to demonstrate how an online password attack is performed;
it must never be exposed to a network.
"""

import base64
from http.server import BaseHTTPRequestHandler, HTTPServer

HOST = "127.0.0.1"
PORT = 8080
VALID_USER = "heidi"
VALID_PASSWORD = "Secret99"


class BasicAuthHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        auth_header = self.headers.get("Authorization", "")
        if auth_header.startswith("Basic "):
            decoded = base64.b64decode(auth_header[6:]).decode("utf-8")
            username, _, password = decoded.partition(":")
            if username == VALID_USER and password == VALID_PASSWORD:
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"Welcome, authenticated user.")
                return
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="demo"')
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"Authentication required.")

    def log_message(self, fmt: str, *args) -> None:
        return


def main() -> None:
    server = HTTPServer((HOST, PORT), BasicAuthHandler)
    print(f"Demo HTTP Basic Auth server listening on http://{HOST}:{PORT}")
    server.serve_forever()


if __name__ == "__main__":
    main()
