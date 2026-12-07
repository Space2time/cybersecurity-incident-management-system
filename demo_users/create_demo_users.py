
import sqlite3
from getpass import getpass
from werkzeug.security import generate_password_hash

DATABASE = "incidents.db"

accounts = [
    ("demo_employee", "employee@example.com", "Employee"),
    ("demo_analyst", "analyst@example.com", "Cybersecurity Analyst"),
    ("demo_admin", "admin@example.com", "Administrator")
]


def create_demo_users():
    conn = sqlite3.connect(DATABASE)

    for username, email, role in accounts:
        password = getpass(f"Enter password for {username}: ")

        if len(password) < 8:
            print("Password must be at least 8 characters. Skipping.")
            continue

        conn.execute("""
            INSERT INTO users (username, email, password, role)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(username) DO UPDATE SET
                email = excluded.email,
                password = excluded.password,
                role = excluded.role
        """, (
            username,
            email,
            generate_password_hash(password),
            role
        ))

        print(f"{username} created or updated.")

    conn.commit()
    conn.close()
    print("Demo accounts setup complete.")


if __name__ == "__main__":
    create_demo_users()
