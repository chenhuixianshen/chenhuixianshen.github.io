import os
from pathlib import Path
from typing import Tuple

from flask import Flask, abort, send_from_directory


BASE_DIR: Path = Path(__file__).resolve().parent
PUBLIC_DIR: Path = BASE_DIR

app = Flask(__name__, static_folder=None)


def _send_file(file_path: Path):
    return send_from_directory(file_path.parent, file_path.name, max_age=0)


@app.get("/")
def serve_root():
    index_file = PUBLIC_DIR / "index.html"
    if index_file.exists():
        return _send_file(index_file)
    abort(404)


@app.get("/<path:requested_path>")
def serve_path(requested_path: str):
    target_path = (PUBLIC_DIR / requested_path).resolve()
    # Prevent path traversal outside the public directory
    try:
        target_path.relative_to(PUBLIC_DIR)
    except ValueError:
        abort(404)

    if target_path.is_dir():
        index_file = target_path / "index.html"
        if index_file.exists():
            return _send_file(index_file)
        abort(404)

    if target_path.exists():
        return _send_file(target_path)

    not_found_file = PUBLIC_DIR / "404.html"
    if not_found_file.exists():
        return _send_file(not_found_file), 404
    abort(404)


@app.errorhandler(404)
def handle_404(_):
    not_found_file = PUBLIC_DIR / "404.html"
    if not_found_file.exists():
        return _send_file(not_found_file), 404
    return "Not Found", 404


if __name__ == "__main__":
    port_str = os.getenv("PORT", "8000")
    try:
        port = int(port_str)
    except ValueError:
        port = 8000
    app.run(host="0.0.0.0", port=port, debug=True)
