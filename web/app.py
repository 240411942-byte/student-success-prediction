import secrets

import click
import psycopg
from flask import Flask, abort, g, redirect, render_template, request, session, url_for

from project import FEATURES, connect, initialize, load_model, metrics, validate
from translations import STRINGS

app = Flask(__name__)
app.secret_key = secrets.token_bytes(32)
app.config.update(
    MAX_CONTENT_LENGTH=16 * 1024,
    SESSION_COOKIE_SAMESITE="Lax",
    TRUSTED_HOSTS=["127.0.0.1", "localhost"],
)
PAGE_SIZE = 25


@app.before_request
def preferences():
    language = request.args.get("lang")
    if language in STRINGS:
        session["lang"] = language
    g.lang = session.get("lang", "en")


@app.after_request
def response_headers(response):
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; base-uri 'none'; object-src 'none'; "
        "frame-ancestors 'none'; form-action 'self'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "no-store"
    return response


@app.context_processor
def translate():
    return {"t": STRINGS[g.lang], "lang": g.lang, "features": FEATURES,
            "language_link": language_link}


def language_link(code):
    params = request.args.to_dict()
    params.update(request.view_args or {})
    params["lang"] = code
    for reserved in ("_anchor", "_method", "_scheme", "_external"):
        params.pop(reserved, None)
    return url_for(request.endpoint or "dashboard", **params)


@app.cli.command("init-db")
def initialize_command():
    with connect() as db:
        count = initialize(db)
    click.echo(f"{count} student records available.")


def page_number():
    return min(1_000_000, max(1, request.args.get("page", 1, type=int)))


@app.get("/")
def dashboard():
    with connect() as db:
        counts = db.execute("""
            SELECT count(*) AS total, count(*) FILTER (WHERE g3 >= 10) AS passed,
                   round(avg(g3), 2) AS average FROM student_data
        """).fetchone()
        history = db.execute("SELECT count(*) AS total FROM web_predictions").fetchone()
        grades = db.execute("""
            SELECT g3, count(*) AS n FROM student_data
            WHERE g3 BETWEEN 0 AND 20 GROUP BY g3 ORDER BY g3
        """).fetchall()
    peak = max((row["n"] for row in grades), default=1)
    return render_template("page.html", view="dashboard", counts=counts,
                           history=history, grades=grades, peak=peak)


@app.get("/students")
def students():
    page = page_number()
    student_id = request.args.get("id", "", type=str).strip()
    status = request.args.get("status", "")
    clauses = []
    values = []
    if student_id:
        if (student_id.isdecimal() and len(student_id) <= 10
                and int(student_id) <= 2147483647):
            clauses.append("student_id = %s")
            values.append(int(student_id))
        else:
            clauses.append("FALSE")
    if status in ("pass", "fail"):
        clauses.append("g3 >= 10" if status == "pass" else "g3 < 10")
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM student_data" + where
            + " ORDER BY student_id LIMIT %s OFFSET %s",
            (*values, PAGE_SIZE + 1, (page - 1) * PAGE_SIZE),
        ).fetchall()
    return render_template("page.html", view="students", rows=rows[:PAGE_SIZE],
                           more=len(rows) > PAGE_SIZE, page=page)


@app.route("/predict", methods=["GET", "POST"])
def predict():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    invalid = False
    if request.method == "POST":
        if not secrets.compare_digest(request.form.get("csrf", "").encode(),
                                      session["csrf"].encode()):
            abort(400)
        try:
            values = validate(request.form)
        except (ValueError, KeyError):
            invalid = True
        if not invalid:
            model = load_model()
            result = int(model.predict([values])[0])
            probability = float(model.predict_proba([values])[0][list(model.classes_).index(1)])
            with connect() as db:
                entry = db.execute("""
                    INSERT INTO web_predictions (studytime, absences, failures, g1, g2,
                                                 predicted_result, pass_probability)
                    VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING id
                """, (*values, result, probability)).fetchone()
            return redirect(url_for("prediction_result", entry_id=entry["id"]), 303)
    return render_template("page.html", view="predict", invalid=invalid), 422 if invalid else 200


@app.get("/history/<int:entry_id>")
def prediction_result(entry_id):
    if entry_id > 9223372036854775807:
        abort(404)
    with connect() as db:
        row = db.execute("SELECT * FROM web_predictions WHERE id = %s", (entry_id,)).fetchone()
    if row is None:
        abort(404)
    return render_template("page.html", view="result", result=row)


@app.get("/history")
def history():
    page = page_number()
    with connect() as db:
        rows = db.execute("""
            SELECT * FROM web_predictions ORDER BY id DESC LIMIT %s OFFSET %s
        """, (PAGE_SIZE + 1, (page - 1) * PAGE_SIZE)).fetchall()
    return render_template("page.html", view="history", rows=rows[:PAGE_SIZE],
                           more=len(rows) > PAGE_SIZE, page=page)


@app.get("/performance")
def performance():
    return render_template("page.html", view="performance", evaluation=metrics())


@app.errorhandler(psycopg.Error)
def database_error(error):
    app.logger.error("PostgreSQL request failed (%s)", type(error).__name__)
    return render_template("page.html", view="unavailable"), 503


@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(413)
def request_error(error):
    # Host validation can fail before a usable routing context exists.
    if request.routing_exception is error and error.code == 400:
        return error
    return render_template("page.html", view=f"error_{error.code}"), error.code


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
