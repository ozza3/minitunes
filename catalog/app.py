import json
import os
import time

import psycopg2
from flask import Flask, jsonify

app = Flask(__name__)
TRACKS_FILE = os.environ.get("TRACKS_FILE", "/app/tracks.json")


def connect():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "db"),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


def init_db():
    """Wait for the database, then load tracks.json into the tracks table."""
    for _ in range(30):
        try:
            conn = connect()
            break
        except psycopg2.OperationalError:
            time.sleep(2)
    else:
        raise RuntimeError("database is not reachable")
    with open(TRACKS_FILE, encoding="utf-8") as f:
        tracks = json.load(f)
    with conn, conn.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS tracks")
        cur.execute(
            "CREATE TABLE tracks (id SERIAL PRIMARY KEY, title TEXT NOT NULL, "
            "artist TEXT NOT NULL, file TEXT NOT NULL, cover TEXT NOT NULL DEFAULT '')"
        )
        cur.executemany(
            "INSERT INTO tracks (title, artist, file, cover) VALUES (%s, %s, %s, %s)",
            [(t["title"], t["artist"], t["file"], t.get("cover", "")) for t in tracks],
        )
    conn.close()


init_db()


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/api/tracks")
def tracks():
    conn = connect()
    with conn, conn.cursor() as cur:
        cur.execute("SELECT id, title, artist, file, cover FROM tracks ORDER BY id")
        rows = cur.fetchall()
    conn.close()
    keys = ("id", "title", "artist", "file", "cover")
    return jsonify([dict(zip(keys, r)) for r in rows])
