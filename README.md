# Cybersecurity Incident Management System

## About the project

CyberGuard is a Flask web application for reporting and tracking cybersecurity incidents. Employees can submit reports and follow their own submissions. Cybersecurity analysts and administrators can review all reports, search and filter incidents, and update report status. Instructors can create an instructor account to review all reports in read-only mode.

## Main features

- Account registration and secure login
- Password hashing and CSRF protection
- Employee incident reporting
- Incident search and filtering for analysts, administrators, and instructors
- Incident detail pages
- Status updates for cybersecurity analysts and administrators
- Role-based access for Employee, Cybersecurity Analyst, Administrator, and Instructor
- Responsive dark navy and cyan interface

## User roles

- **Employee:** Create incident reports and view only reports submitted by that account.
- **Cybersecurity Analyst:** View all reports, search/filter reports, view details, and update statuses.
- **Administrator:** View all reports, search/filter reports, view details, and update statuses.
- **Instructor:** View all reports and details in read-only mode. An instructor access code is required during registration.

## Requirements

- Python 3.10 or newer
- pip
- A web browser

## Run the application on macOS

1. Download and unzip the project, then open the project folder in VS Code.
2. Open the VS Code terminal in the project folder.
3. Create a virtual environment:

   ```bash
   python3 -m venv .venv
   ```

4. Activate it:

   ```bash
   source .venv/bin/activate
   ```

5. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

6. Set the required application secret and instructor registration code:

   ```bash
   export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
   export INSTRUCTOR_ACCESS_CODE='CIMS-CLASS-2026'
   ```

   Keep these values in the same terminal session while running the app. The instructor access code is shared with the course instructor so they can register an Instructor account. For a public deployment, configure a private access code rather than using this classroom demo code.

7. Start the application:

   ```bash
   python3 app.py
   ```

8. Open this address in your browser:

   `http://127.0.0.1:5000`

The first run automatically creates the SQLite database file (`incidents.db`). Keep the terminal open while using the application. Press `Control + C` in the terminal to stop it.

## Demo accounts

After starting the app once, stop it with `Control + C` and create the demo accounts:

```bash
python3 demo_users/create_demo_users.py
```

When prompted, enter `testing123` for each of the three accounts below. The password will not show while typing. Then restart the app with `python3 app.py`.

| Username | Role | Password |
|---|---|---|
| `demo_employee` | Employee | `testing123` |
| `demo_analyst` | Cybersecurity Analyst | `testing123` |
| `demo_admin` | Administrator | `testing123` |

## Instructor account

The instructor can create their own account from **Create account** on the landing page:

1. Choose **Instructor (requires access code)** as the account type.
2. Enter their own username, school email, and password.
3. Enter the instructor access code: `CIMS-CLASS-2026`.
4. Log in. The Instructor role can view every incident report and incident detail, but cannot change report statuses or access analyst/admin-only status controls.

The instructor code must match the `INSTRUCTOR_ACCESS_CODE` value set in the terminal before the app starts.

## Suggested project demonstration

1. Open the landing page and explain the purpose of the system.
2. Register or log in as an Employee.
3. Submit a sample incident (for example, a phishing report).
4. Show that the Employee can see their own report.
5. Log out and sign in as `demo_analyst` or `demo_admin`.
6. Show the full incident list, search/filter controls, incident details, and status update.
7. Log out and demonstrate the Instructor account to show that the instructor can view all reports in read-only mode.

## Technology

Python, Flask, Flask-WTF, SQLite, HTML, CSS, and JavaScript.

## GitHub repository

https://github.com/Space2time/cybersecurity-incident-management-system
