
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "development-secret-key-change-before-submission"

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

    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(users)").fetchall()
    ]

    if "role" not in columns:
        conn.execute("""
            ALTER TABLE users
            ADD COLUMN role TEXT NOT NULL DEFAULT 'Employee'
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
    return session.get("role") in [
        "Cybersecurity Analyst",
        "Administrator"
    ]


@app.route("/")
def home():
    if login_required():
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    success = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not username or not email or not password:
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
                    VALUES (?, ?, ?, 'Employee')
                """, (
                    username,
                    email,
                    generate_password_hash(password)
                ))

                conn.commit()
                success = "Account created successfully! You can now log in."

            except sqlite3.IntegrityError:
                error = "Username or email already exists."

            finally:
                conn.close()

    return render_template(
        "register.html",
        error=error,
        success=success
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db()

        user = conn.execute("""
            SELECT * FROM users WHERE username = ?
        """, (username,)).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):
            session.clear()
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

    return render_template(
        "dashboard.html",
        username=session["username"],
        role=session["role"]
    )


@app.route("/incidents", methods=["GET", "POST"])
def incidents():
    if not login_required():
        return redirect(url_for("login"))

    error = None
    success = None

    conn = get_db()

    if request.method == "POST":
        incident_type = request.form.get("incident_type", "").strip()
        description = request.form.get("description", "").strip()
        incident_date = request.form.get("incident_date", "").strip()
        severity = request.form.get("severity", "").strip()
        affected_system = request.form.get("affected_system", "").strip()

        valid_types = [
            "Phishing",
            "Malware",
            "Unauthorized Access",
            "Suspicious Login",
            "Data Breach",
            "Other"
        ]

        valid_severities = [
            "Low",
            "Medium",
            "High",
            "Critical"
        ]

        if not all([
            incident_type,
            description,
            incident_date,
            severity,
            affected_system
        ]):
            error = "All fields are required."

        elif incident_type not in valid_types:
            error = "Select a valid incident type."

        elif severity not in valid_severities:
            error = "Select a valid severity."

        else:
            conn.execute("""
                INSERT INTO incidents (
                    user_id,
                    incident_type,
                    description,
                    incident_date,
                    severity,
                    affected_system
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
            success = "Incident submitted successfully!"

    search = request.args.get("search", "").strip()
    severity_filter = request.args.get("severity", "").strip()
    status_filter = request.args.get("status", "").strip()

    if analyst_required():

        query = """
            SELECT incidents.*, users.username
            FROM incidents
            JOIN users ON incidents.user_id = users.id
            WHERE 1=1
        """

        parameters = []

        if search:
            query += """
                AND (
                    CAST(incidents.incident_id AS TEXT) LIKE ?
                    OR incidents.incident_type LIKE ?
                    OR incidents.affected_system LIKE ?
                )
            """
            search_value = "%" + search + "%"
            parameters.extend([
                search_value,
                search_value,
                search_value
            ])

        if severity_filter in ["Low", "Medium", "High", "Critical"]:
            query += " AND incidents.severity = ?"
            parameters.append(severity_filter)

        if status_filter in ["Open", "Investigating", "Resolved"]:
            query += " AND incidents.status = ?"
            parameters.append(status_filter)

        query += " ORDER BY incidents.incident_id DESC"

        reports = conn.execute(query, parameters).fetchall()

    else:

        reports = conn.execute("""
            SELECT *
            FROM incidents
            WHERE user_id = ?
            ORDER BY incident_id DESC
        """, (session["user_id"],)).fetchall()

    conn.close()

    return render_template(
        "incidents.html",
        reports=reports,
        error=error,
        success=success,
        role=session["role"],
        search=search
    )


@app.route("/incidents/<int:incident_id>/status", methods=["POST"])
def update_status(incident_id):
    if not login_required():
        return redirect(url_for("login"))

    if not analyst_required():
        return "Access denied. Analyst or Administrator required.", 403

    new_status = request.form.get("status", "").strip()

    valid_statuses = [
        "Open",
        "Investigating",
        "Resolved"
    ]

    if new_status not in valid_statuses:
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


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
