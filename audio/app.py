import os
import socket

from flask import Flask, jsonify, send_from_directory

app = Flask(__name__)
MUSIC_DIR = os.environ.get("MUSIC_DIR", "/music")


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/audio/_whoami")
def whoami():
    # shows which container answered (used in the demo to prove load balancing)
    return jsonify(instance=socket.gethostname())


@app.route("/audio/<path:filename>")
def audio(filename):
    return send_from_directory(MUSIC_DIR, filename)
