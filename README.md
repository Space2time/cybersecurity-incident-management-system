# Cybersecurity Incident Management System

## About the Project

This project is a website that lets employees report cybersecurity incidents. Analysts and administrators can log in, look at reports, search for incidents, and change their status.

The main idea is to make reporting incidents and keeping track of them easier.

## Features

- Create an account and log in
- Report cybersecurity incidents
- View submitted reports
- Search and filter incidents
- View details about each report
- Update incident status
- Different access for each user role
- Log out

## User Roles

- **Employee:** Can report incidents and view their own reports.
- **Cybersecurity Analyst:** Can view all reports, search incidents, and update their status.
- **Administrator:** Can manage and view all incident reports.

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- GitHub

## How to Run the Project

1. Download or clone the project from GitHub.
2. Open the project folder in VS Code.
3. Open the terminal and create a virtual environment using `python3 -m venv .venv`.
4. Activate it using `source .venv/bin/activate`.
5. Install the required packages using `pip install -r requirements.txt`.
6. Create a secret key using `python -c "import secrets; print(secrets.token_hex(32))"`.
7. Copy the key and set it in the terminal using `export SECRET_KEY='paste-your-key-here'`.
8. Start the website using `python app.py`.
9. Open your browser and go to `http://127.0.0.1:5000`.

## Demo Accounts

The project has three demo accounts:

| Username | Role |
|---|---|
| demo_employee | Employee |
| demo_analyst | Cybersecurity Analyst |
| demo_admin | Administrator |

All three accounts use the password created during setup.

To create the demo accounts, run the application once first so the database gets created. Stop the application by pressing Control + C, then run `python demo_users/create_demo_users.py`.

## GitHub Repository

https://github.com/Space2time/cybersecurity-incident-management-system