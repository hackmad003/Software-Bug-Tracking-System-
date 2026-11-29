import mysql.connector
from flask import Flask, redirect, render_template, render_template_string, request, url_for

import db

app = Flask(__name__)

# Must match the "more than five bugs" text in report.html.
REPORT_MIN_BUGS = 5

LIST_SQL = """
SELECT bug_id, project_id, title, severity, status, created_at
FROM bug
ORDER BY bug_id
"""

SEARCH_SQL = """
SELECT bug_id, project_id, title, severity, status, created_at
FROM bug
WHERE title LIKE %s
ORDER BY bug_id
"""

# D4 Q2
REPORT_SQL = """
SELECT p.project_id, p.name, COUNT(*) AS bug_count
FROM project p
JOIN bug b ON b.project_id = p.project_id
GROUP BY p.project_id, p.name
HAVING COUNT(*) > %s
ORDER BY bug_count DESC, p.name
"""

# D4 Q8
INSERT_SQL = """
INSERT INTO bug (project_id, title, description, severity, status)
VALUES (%s, %s, %s, %s, %s)
"""


@app.get("/")
def index():
    return redirect(url_for("bugs"))


@app.get("/bugs")
def bugs():
    return render_template("bugs.html", bugs=db.query(LIST_SQL))


@app.get("/search")
def search():
    q = request.args.get("q", "").strip()
    rows = []
    if q:
        # Treat % and _ as literal characters, not LIKE wildcards.
        escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        rows = db.query(SEARCH_SQL, (f"%{escaped}%",))
    return render_template("search.html", q=q, bugs=rows)


@app.get("/report")
def report():
    return render_template("report.html", rows=db.query(REPORT_SQL, (REPORT_MIN_BUGS,)))


@app.route("/new_bug", methods=["GET", "POST"])
def new_bug():
    error = success = None
    if request.method == "POST":
        # Empty fields become NULL so MySQL enforces NOT NULL.
        fields = ("project_id", "title", "description", "severity", "status")
        values = tuple(request.form.get(f, "").strip() or None for f in fields)
        try:
            bug_id = db.execute(INSERT_SQL, values)
            success = f"Bug {bug_id} was added."
        except mysql.connector.Error as exc:
            error = f"The bug was not added. Database error: {exc}"
    return render_template("new_bug.html", error=error, success=success)


@app.errorhandler(mysql.connector.Error)
def database_error(exc):
    page = (
        '{% extends "base.html" %}{% block content %}<h2>Database error</h2>'
        '<p class="error">{{ message }}</p>{% endblock %}'
    )
    return render_template_string(page, message=str(exc)), 500


if __name__ == "__main__":
    app.run(debug=True)
