import sqlite3
from getpass import getpass
from werkzeug.security import generate_password_hash

DATABASE = "upi_fraud.db"

print("===== CREATE ADMIN ACCOUNT =====")

username = input("Enter admin username: ").strip()
password = getpass("Enter admin password: ")
confirm_password = getpass("Confirm admin password: ")

if not username:
    print("Username cannot be empty.")
elif len(password) < 8:
    print("Password must contain at least 8 characters.")
elif password != confirm_password:
    print("Passwords do not match.")
else:
    password_hash = generate_password_hash(password)

    with sqlite3.connect(DATABASE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)

        try:
            conn.execute("""
                INSERT INTO admins (username, password_hash)
                VALUES (?, ?)
            """, (username, password_hash))

            conn.commit()
            print("Admin account created successfully!")

        except sqlite3.IntegrityError:
            print("This username already exists.")