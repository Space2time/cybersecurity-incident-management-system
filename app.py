
import os
import sqlite3
from datetime import timedelta

from flask import Flask, render_template, request, redirect, url_for, session
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
app.config["INSTRUCTOR_ACCESS_CODE"] = os.environ.get("INSTRUCTOR_ACCESS_CODE", "")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY environment variable is required.")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.environ.get("COOKIE_SECURE", "false").lower() == "true"
)
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)

csrf = CSRFProtect(app)

DATABASE = "incidents.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Employee'
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS incidents (
            incident_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            incident_type TEXT NOT NULL,
            description TEXT NOT NULL,
            incident_date TEXT NOT NULL,
            severity TEXT NOT NULL,
            affected_system TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


def login_required():
    return "user_id" in session


def analyst_required():
    # Instructors can review every report, but cannot change report status.
    return session.get("role") in [
        "Cybersecurity Analyst",
        "Administrator",
        "Instructor"
    ]


def can_update_status():
    return session.get("role") in ["Cybersecurity Analyst", "Administrator"]


@app.route("/")
def home():
    if login_required():
        return redirect(url_for("dashboard"))
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    success = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        requested_role = request.form.get("account_type", "Employee")
        instructor_code = request.form.get("instructor_code", "")
        role = "Employee"

        if requested_role == "Instructor":
            configured_code = app.config.get("INSTRUCTOR_ACCESS_CODE", "")
            if not configured_code or instructor_code != configured_code:
                error = "The instructor access code is incorrect."
            else:
                role = "Instructor"

        if error:
            pass
        elif not username or not email or not password:
            error = "All fields are required."
        elif "@" not in email or "." not in email.split("@")[-1]:
            error = "Enter a valid email address."
        elif len(password) < 8:
            error = "Password must be at least 8 characters."
        else:
            conn = get_db()

            try:
                conn.execute("""
                    INSERT INTO users (username, email, password, role)
                    VALUES (?, ?, ?, ?)
                """, (
                    username,
                    email,
                    generate_password_hash(password),
                    role
                ))
                conn.commit()
                success = "Account created successfully! You can now log in."

            except sqlite3.IntegrityError:
                error = "Username or email already exists."

            finally:
                conn.close()

    return render_template("register.html", error=error, success=success)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session.permanent = True
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

            return redirect(url_for("dashboard"))

        error = "Invalid username or password."

    return render_template("login.html", error=error)


@app.route("/dashboard")
def dashboard():
    if not login_required():
        return redirect(url_for("login"))

    conn = get_db()
    if analyst_required():
        total_reports = conn.execute("SELECT COUNT(*) FROM incidents").fetchone()[0]
        open_reports = conn.execute("SELECT COUNT(*) FROM incidents WHERE status = 'Open'").fetchone()[0]
    else:
        total_reports = conn.execute("SELECT COUNT(*) FROM incidents WHERE user_id = ?", (session["user_id"],)).fetchone()[0]
        open_reports = conn.execute("SELECT COUNT(*) FROM incidents WHERE user_id = ? AND status = 'Open'", (session["user_id"],)).fetchone()[0]
    conn.close()

    return render_template(
        "dashboard.html",
        username=session["username"],
        role=session["role"],
        total_reports=total_reports,
        open_reports=open_reports
    )


@app.route("/incidents", methods=["GET", "POST"])
def incidents():
    if not login_required():
        return redirect(url_for("login"))

    error = None
    success = None

    if request.method == "POST":
        incident_type = request.form.get("incident_type", "").strip()
        description = request.form.get("description", "").strip()
        incident_date = request.form.get("incident_date", "").strip()
        severity = request.form.get("severity", "").strip()
        affected_system = request.form.get("affected_system", "").strip()

        valid_types = [
            "Phishing", "Malware", "Unauthorized Access",
            "Suspicious Login", "Data Breach", "Other"
        ]
        valid_severities = ["Low", "Medium", "High", "Critical"]

        if not all([
            incident_type, description, incident_date,
            severity, affected_system
        ]):
            error = "All fields are required."
        elif incident_type not in valid_types:
            error = "Select a valid incident type."
        elif severity not in valid_severities:
            error = "Select a valid severity."
        else:
            conn = get_db()
            conn.execute("""
                INSERT INTO incidents (
                    user_id, incident_type, description,
                    incident_date, severity, affected_system
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                session["user_id"],
                incident_type,
                description,
                incident_date,
                severity,
                affected_system
            ))
            conn.commit()
            conn.close()

            success = "Incident submitted successfully!"

    search = request.args.get("search", "").strip()
    type_filter = request.args.get("incident_type", "").strip()
    severity_filter = request.args.get("severity", "").strip()
    status_filter = request.args.get("status", "").strip()
    date_filter = request.args.get("incident_date", "").strip()

    conn = get_db()

    query = """
        SELECT incidents.*, users.username
        FROM incidents
        JOIN users ON incidents.user_id = users.id
        WHERE 1=1
    """
    parameters = []

    if not analyst_required():
        query += " AND incidents.user_id = ?"
        parameters.append(session["user_id"])
    else:
        if search:
            query += """
                AND (
                    CAST(incidents.incident_id AS TEXT) LIKE ?
                    OR incidents.incident_type LIKE ?
                    OR incidents.description LIKE ?
                    OR incidents.affected_system LIKE ?
                    OR users.username LIKE ?
                )
            """
            search_value = "%" + search + "%"
            parameters.extend([search_value] * 5)

        if type_filter in [
            "Phishing", "Malware", "Unauthorized Access",
            "Suspicious Login", "Data Breach", "Other"
        ]:
            query += " AND incidents.incident_type = ?"
            parameters.append(type_filter)

        if severity_filter in ["Low", "Medium", "High", "Critical"]:
            query += " AND incidents.severity = ?"
            parameters.append(severity_filter)

        if status_filter in ["Open", "Investigating", "Resolved"]:
            query += " AND incidents.status = ?"
            parameters.append(status_filter)

        if date_filter:
            query += " AND incidents.incident_date = ?"
            parameters.append(date_filter)

    query += " ORDER BY incidents.incident_id DESC"

    reports = conn.execute(query, parameters).fetchall()
    conn.close()

    return render_template(
        "incidents.html",
        reports=reports,
        error=error,
        success=success,
        role=session["role"],
        search=search,
        type_filter=type_filter,
        severity_filter=severity_filter,
        status_filter=status_filter,
        date_filter=date_filter
    )


@app.route("/incidents/<int:incident_id>")
def incident_details(incident_id):
    if not login_required():
        return redirect(url_for("login"))

    conn = get_db()

    incident = conn.execute("""
        SELECT incidents.*, users.username
        FROM incidents
        JOIN users ON incidents.user_id = users.id
        WHERE incidents.incident_id = ?
    """, (incident_id,)).fetchone()

    conn.close()

    if incident is None:
        return "Incident not found.", 404

    if not analyst_required() and incident["user_id"] != session["user_id"]:
        return "Access denied. You can only view your own incidents.", 403

    return render_template(
        "incident_details.html",
        incident=incident,
        role=session["role"]
    )


@app.route("/incidents/<int:incident_id>/status", methods=["POST"])
def update_status(incident_id):
    if not login_required():
        return redirect(url_for("login"))

    if not can_update_status():
        return "Access denied. Analyst or Administrator required.", 403

    new_status = request.form.get("status", "").strip()

    if new_status not in ["Open", "Investigating", "Resolved"]:
        return "Invalid incident status.", 400

    conn = get_db()

    incident = conn.execute("""
        SELECT incident_id FROM incidents
        WHERE incident_id = ?
    """, (incident_id,)).fetchone()

    if incident is None:
        conn.close()
        return "Incident not found.", 404

    conn.execute("""
        UPDATE incidents
        SET status = ?
        WHERE incident_id = ?
    """, (new_status, incident_id))

    conn.commit()
    conn.close()

    return redirect(url_for("incidents"))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    init_db()
    app.run(debug=False)
