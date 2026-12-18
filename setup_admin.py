"""Create the first CitySprint administrator. Run once after configuring .env."""
import getpass
from db import initialize_database, fetch_one, execute
from security import hash_password

def main():
    initialize_database()
    print("CitySprint - Create administrator")
    full_name = input("Full name: ").strip()
    email = input("Email: ").strip().lower()
    username = input("Username: ").strip()
    phone = input("Phone: ").strip()
    password = getpass.getpass("Password (8+ characters): ")
    confirm = getpass.getpass("Confirm password: ")
    if password != confirm:
        print("Passwords do not match.")
        return
    if fetch_one("SELECT id FROM users WHERE role='admin' LIMIT 1"):
        print("An administrator already exists. Ask an existing admin to create another account.")
        return
    execute(
        """INSERT INTO users
        (role, full_name, email, username, phone, gender, address, password_hash)
        VALUES ('admin',%s,%s,%s,%s,'Prefer not to say','CitySprint Office',%s)""",
        (full_name, email, username, phone, hash_password(password))
    )
    print("Administrator account created successfully.")

if __name__ == "__main__":
    main()
