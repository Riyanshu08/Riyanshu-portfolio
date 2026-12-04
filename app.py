import os
import re
import sqlite3
from datetime import datetime, timezone

from flask import Flask, g, jsonify, render_template, request

import data

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "messages.db")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
portfolio = data.PROFILE

# ---------- database (SQLite, built into Python) ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS messages (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 name TEXT NOT NULL,
                 email TEXT NOT NULL,
                 message TEXT NOT NULL,
                 created_at TEXT NOT NULL)"""
        )


# ---------- pages ----------
@app.route("/")
def index():
    return render_template(
        "index.html",
        p=data.PROFILE, about=data.ABOUT, stats=data.STATS,
        pi=data.PROJECTS_INTRO, projects=data.PROJECTS,
        skills=data.SKILLS, experience=data.EXPERIENCE,
        year=datetime.now().year,
    )


# ---------- API ----------
@app.route("/api/contact", methods=["POST"])
def contact():
    body = request.get_json(silent=True) or {}
    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip()
    message = (body.get("message") or "").strip()

    if not name or not message:
        return jsonify(ok=False, error="Name and message are required."), 400
    if not EMAIL_RE.match(email):
        return jsonify(ok=False, error="Please enter a valid email."), 400
    if len(message) > 3000:
        return jsonify(ok=False, error="Message is too long."), 400

    db = get_db()
    db.execute(
        "INSERT INTO messages (name, email, message, created_at) VALUES (?,?,?,?)",
        (name, email, message, datetime.now(timezone.utc).isoformat()),
    )
    db.commit()
    return jsonify(ok=True, message="Thanks! Your message has been sent.")


@app.route("/admin/messages")
def admin_messages():
    """Simple viewer. Visit /admin/messages?key=YOUR_KEY (set ADMIN_KEY env var)."""
    if request.args.get("key") != os.environ.get("ADMIN_KEY", "change-me"):
        return jsonify(error="unauthorized"), 401
    rows = get_db().execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    return jsonify([dict(r) for r in rows])


init_db()

if __name__ == "__main__":
    app.run(debug=True)
