"""Flask starter for alwaysdata (free plan friendly).

- Talks to MariaDB/MySQL through PyMySQL (pure Python, nothing to compile).
- All secrets come from environment variables (see .env.example).
- The app still loads if the database isn't configured yet, so you can
  deploy first and connect the database afterwards.
"""
import os
from contextlib import contextmanager

import pymysql
from dotenv import load_dotenv
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

load_dotenv()  # reads .env locally; on alwaysdata use the site's Environment field

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    body VARCHAR(200) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) CHARACTER SET utf8mb4
"""

_schema_ready = False


def db_config():
    return {
        "host": os.environ.get("DB_HOST", "127.0.0.1"),
        "port": int(os.environ.get("DB_PORT", "3306")),
        "user": os.environ.get("DB_USER", ""),
        "password": os.environ.get("DB_PASSWORD", ""),
        "database": os.environ.get("DB_NAME", ""),
        "charset": "utf8mb4",
        "cursorclass": pymysql.cursors.DictCursor,
        "connect_timeout": 5,
    }


@contextmanager
def get_db():
    conn = pymysql.connect(**db_config())
    try:
        yield conn
    finally:
        conn.close()


def ensure_schema():
    """Create the tables once per process."""
    global _schema_ready
    if _schema_ready:
        return
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(SCHEMA)
        conn.commit()
    _schema_ready = True


@app.route("/")
def index():
    notes, db_error = [], None
    try:
        ensure_schema()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id, body, created_at FROM notes ORDER BY id DESC LIMIT 20")
                notes = cur.fetchall()
    except Exception as exc:  # shows the problem on the page instead of a 500
        db_error = f"{type(exc).__name__}: {exc}"
    return render_template("index.html", notes=notes, db_error=db_error)


@app.route("/notes", methods=["POST"])
def add_note():
    body = request.form.get("body", "").strip()
    if not body:
        flash("Write something before saving.")
    elif len(body) > 200:
        flash("Notes can be up to 200 characters.")
    else:
        try:
            ensure_schema()
            with get_db() as conn:
                with conn.cursor() as cur:
                    cur.execute("INSERT INTO notes (body) VALUES (%s)", (body,))
                conn.commit()
            flash("Note saved.")
        except Exception as exc:
            flash(f"Could not save the note: {exc}")
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return "ok"


@app.route("/db-check")
def db_check():
    try:
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT VERSION() AS version")
                version = cur.fetchone()["version"]
        return jsonify(ok=True, version=version)
    except Exception as exc:
        return jsonify(ok=False, error=f"{type(exc).__name__}: {exc}"), 500


if __name__ == "__main__":
    app.run(debug=True)
