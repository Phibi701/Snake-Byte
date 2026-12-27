
import os
import subprocess
import threading

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.join(BASE_DIR, "snake_backend")

backend_process = None
backend_lock = threading.Lock()


def start_backend():
    global backend_process

    if backend_process is None or backend_process.poll() is not None:
        backend_process = subprocess.Popen(
            [BACKEND, "server"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
            cwd=BASE_DIR
        )


def backend_call(command):
    with backend_lock:
        start_backend()

        backend_process.stdin.write(command + "\n")
        backend_process.stdin.flush()

        return backend_process.stdout.readline().strip()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/check", methods=["POST"])
def check_collision():
    data = request.get_json(silent=True) or {}
    segments = data.get("segments", [])

    try:
        points = [
            f"{int(segment['x'])},{int(segment['y'])}"
            for segment in segments
        ]

        result = backend_call("check " + " ".join(points))
        return jsonify({"collision": result == "1"})

    except Exception:
        return jsonify({"error": "Collision check failed"}), 500


@app.route("/api/scores")
def scores():
    try:
        result = backend_call("scores")
        values = [int(x) for x in result.split(",") if x.strip()]
        return jsonify({"scores": values})
    except Exception:
        return jsonify({"error": "Could not load scores"}), 500


@app.route("/api/addscore", methods=["POST"])
def add_score():
    data = request.get_json(silent=True) or {}

    try:
        score = int(data.get("score", 0))

        if score < 0 or score > 1000000:
            return jsonify({"error": "Invalid score"}), 400

        result = backend_call(f"addscore {score}")
        values = [int(x) for x in result.split(",") if x.strip()]

        return jsonify({"scores": values})

    except Exception:
        return jsonify({"error": "Could not save score"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
