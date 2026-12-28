"""Optional Flask web adapter; core rendering remains independent of Flask."""
from pathlib import Path
from .core import Settings, frame

STATIC = Path(__file__).with_name("static")


def create_app():
    """Create an appliance-preview server with strict JSON input validation."""
    from flask import Flask, jsonify, request, send_from_directory

    app = Flask(__name__, static_folder=None)
    app.config["MAX_CONTENT_LENGTH"] = 4096

    @app.get("/")
    def index():
        """Serve the same interface as the dependency-free adapter."""
        return send_from_directory(STATIC, "index.html")

    @app.post("/api/frame")
    def preview():
        """Validate the request and return a device-independent frame."""
        # The server computes a synthetic snapshot, never fetching live data.
        try:
            settings = Settings.from_mapping(request.get_json(silent=True))
            return jsonify(frame(settings))
        except ValueError as error:
            return jsonify({"error": str(error)}), 400

    return app


if __name__ == "__main__":
    # Loopback-only development preview. No debug server or external binding.
    create_app().run(host="localhost", port=8000, debug=False)
