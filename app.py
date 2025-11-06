from flask import Flask, jsonify, send_from_directory, request
from pathlib import Path
import os
import sys
import argparse
import socket
import logging

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

@app.route("/")
def serve_smoke_test():
    """
    Serve the smoke-test HTML file to verify UI rendering without static folder dependencies.
    """
    base_dir = Path(__file__).resolve().parent
    filename = "test_index.html"
    file_path = base_dir / filename
    if not file_path.is_file():
        app.logger.error(f"Smoke test file not found: {file_path}")
        return "Smoke test file not found.", 404
    return send_from_directory(base_dir, filename)


@app.route("/api/health")
def health_check():
    """
    Health check endpoint for automated monitoring.
    Returns JSON with status 'ok'.
    """
    response = jsonify({"status": "ok"})
    response.headers["Cache-Control"] = "no-store"
    return response


def find_free_port():
    """
    Find a free port on localhost by binding to port 0.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def parse_cli_args():
    """
    Parse command line arguments for host and port.
    """
    parser = argparse.ArgumentParser(description="Run the Carpool Flask server.")
    parser.add_argument(
        "--host",
        type=str,
        default="0.0.0.0",
        help="Host IP to listen on (default: 0.0.0.0)"
    )
    parser.add_argument(
        "--port",
        type=int,
        help="Port number to listen on (overrides environment variables)"
    )
    args = parser.parse_args()
    return args.host, args.port


if __name__ == "__main__":
    host, port = parse_cli_args()

    # Environment variable precedence for port
    env_port = os.getenv("PREVIEW_SERVER_PORT") or os.getenv("PORT")
    if port is None:
        if env_port:
            try:
                port = int(env_port)
            except ValueError:
                app.logger.warning(f"Invalid port value in environment: {env_port}. Falling back to random port.")
                port = find_free_port()
        else:
            port = find_free_port()

    app.logger.info(f"Starting server on {host}:{port} (debug=False)")
    # Critical: debug=False to avoid multiprocessing semaphore leaks
    app.run(host=host, port=port, debug=False)