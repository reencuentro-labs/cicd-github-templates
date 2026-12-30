import os
from http.server import BaseHTTPRequestHandler, HTTPServer


def greeting() -> str:
    return os.environ.get("SAMPLE_GREETING", "hello")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.send_response(200 if self.path == "/health" else 404)
        self.end_headers()
        self.wfile.write(greeting().encode())


if __name__ == "__main__":
    HTTPServer(("", int(os.environ.get("PORT", "8080"))), Handler).serve_forever()
