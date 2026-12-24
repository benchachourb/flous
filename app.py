"""Flous: a small expense tracker (Flask + SQLite). Run: python app.py"""
import csv
import io
import secrets
import sqlite3
from datetime import date
from pathlib import Path

from flask import (
    Flask,
    Response,
    abort,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

CATEGORIES = ["ماكلة", "نقل", "كراء وفواتير", "صحة", "قراية", "ترفيه", "أخرى"]


def parse_expense(form) -> tuple[int, str, str, str]:
    """Validate the form. Returns (centimes, category, note, day) or raises ValueError."""
    amount = float(form.get("amount", "").replace(",", "."))
    if not 0 < amount <= 100_000_000:  # also rejects nan and inf
        raise ValueError("المبلغ لازم يكون أكبر من صفر")
    category = form.get("category", "")
    if category not in CATEGORIES:
        raise ValueError("صنف غير معروف")
    day = date.fromisoformat(form.get("day", "")).isoformat()
    return round(amount * 100), category, form.get("note", "").strip()[:100], day


def create_app(database: str | Path = Path(__file__).with_name("flous.db")) -> Flask:
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(32)

    def db() -> sqlite3.Connection:
        if "db" not in g:
            g.db = sqlite3.connect(database)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close(_):
        if "db" in g:
            g.db.close()

    with sqlite3.connect(database) as con:
        con.execute(
            "CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY,"
            " cents INTEGER NOT NULL, category TEXT NOT NULL, note TEXT, day TEXT NOT NULL)"
        )

    @app.before_request
    def csrf():
        session.setdefault("token", secrets.token_hex(16))
        if request.method == "POST" and request.form.get("token") != session["token"]:
            abort(400)

    def page(error=None, status=200):
        rows = db().execute("SELECT * FROM expenses ORDER BY day DESC, id DESC").fetchall()
        totals = db().execute(
            "SELECT category, SUM(cents) AS cents FROM expenses GROUP BY category ORDER BY cents DESC"
        ).fetchall()
        return render_template(
            "index.html", rows=rows, totals=totals, total=sum(t["cents"] for t in totals),
            categories=CATEGORIES, today=date.today().isoformat(), error=error,
        ), status

    @app.get("/")
    def index():
        return page()

    @app.post("/add")
    def add():
        try:
            values = parse_expense(request.form)
        except ValueError:
            return page("راجع المبلغ والصنف والتاريخ", 400)
        with db() as con:
            con.execute("INSERT INTO expenses (cents, category, note, day) VALUES (?,?,?,?)", values)
        return redirect(url_for("index"))

    @app.post("/delete/<int:expense_id>")
    def delete(expense_id):
        with db() as con:
            con.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return redirect(url_for("index"))

    @app.get("/export.csv")
    def export():
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(["day", "category", "amount", "note"])
        for r in db().execute("SELECT * FROM expenses ORDER BY day, id"):
            note = r["note"] or ""
            if note.startswith(("=", "+", "-", "@", "\t", "\r")):  # stop spreadsheet formulas
                note = "'" + note
            writer.writerow([r["day"], r["category"], f"{r['cents'] / 100:.2f}", note])
        return Response("\ufeff" + out.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=flous.csv"})

    return app


if __name__ == "__main__":
    create_app().run()
