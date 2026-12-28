"""Dependency-free local adapter for the same browser and frame model."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from .core import Settings, frame

STATIC = Path(__file__).with_name("static")


class PreviewHandler(BaseHTTPRequestHandler):
    """Route only the explicitly supported preview endpoints."""
    def respond(self, status, content, content_type):
        """Send accurate lengths and avoid caching evolving preview frames."""
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def respond_json(self, status, data):
        """Serialize the shared frame or a descriptive validation error."""
        self.respond(status, json.dumps(data).encode(), "application/json")

    def do_GET(self):
        """Serve only the known HTML template, preventing arbitrary file reads."""
        if self.path == "/":
            self.respond(200, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
        else:
            self.respond_json(404, {"error": "Not found."})

    def do_POST(self):
        """Parse a bounded JSON request and render it without external data."""
        if self.path != "/api/frame":
            self.respond_json(404, {"error": "Not found."})
            return
        try:
            # Bound request size before parsing untrusted input.
            length = int(self.headers.get("Content-Length", "0"))
            if not 1 <= length <= 4096:
                raise ValueError("Request must be between 1 and 4096 bytes.")
            data = json.loads(self.rfile.read(length))
            self.respond_json(200, frame(Settings.from_mapping(data)))
        except (ValueError, UnicodeError) as error:
            self.respond_json(400, {"error": str(error)})


if __name__ == "__main__":
    with ThreadingHTTPServer(("localhost", 8000), PreviewHandler) as server:
        print("Local preview: localhost:8000")
        server.serve_forever()
