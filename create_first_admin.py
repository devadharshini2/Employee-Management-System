
import re
import sys
from getpass import getpass

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from database import engine
from models import User
from security import hash_password


# This script creates ONLY the first administrator.
# It cannot create another admin after one already exists.

LOCK_NAME = "ems_first_admin_setup"


def get_required_input(label):
    while True:
        value = input(label).strip()

        if value:
            return value

        print("Error: This field is mandatory.\n")


def get_valid_email():
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

    while True:
        email = get_required_input("Admin Email: ").lower()

        if re.fullmatch(pattern, email):
            return email

        print("Error: Enter a valid email address.\n")


def get_valid_phone():
    while True:
        phone = get_required_input("Phone Number: ")

        if re.fullmatch(r"[0-9]{10}", phone):
            return phone

        print("Error: Enter a valid 10-digit phone number.\n")


def get_valid_password():
    while True:
        password = getpass("Password: ")
        confirm_password = getpass("Confirm Password: ")

        if not password or not confirm_password:
            print("Error: Both password fields are mandatory.\n")
            continue

        if len(password) < 12:
            print("Error: Password must have at least 12 characters.\n")
            continue

        if len(password) > 72:
            print("Error: Use a password of 72 characters or fewer.\n")
            continue

        if not re.search(r"[A-Z]", password):
            print("Error: Include an uppercase letter.\n")
            continue

        if not re.search(r"[a-z]", password):
            print("Error: Include a lowercase letter.\n")
            continue

        if not re.search(r"[0-9]", password):
            print("Error: Include a number.\n")
            continue

        if not re.search(r"[^A-Za-z0-9]", password):
            print("Error: Include a special character.\n")
            continue

        if password != confirm_password:
            print("Error: Passwords do not match.\n")
            continue

        return password


def main():
    print("\n====================================")
    print(" EMPLOYEE MANAGEMENT SYSTEM")
    print(" FIRST ADMIN ACCOUNT SETUP")
    print("====================================\n")

    connection = None
    session = None
    lock_acquired = False

    try:
        # Obtain a database-level lock so two setup
        # processes cannot create admins simultaneously.
        connection = engine.connect()

        result = connection.execute(
            text("SELECT GET_LOCK(:name, 10)"),
            {"name": LOCK_NAME}
        ).scalar()

        if result != 1:
            print("Error: Could not obtain the setup lock.")
            sys.exit(1)

        lock_acquired = True

        session = Session(bind=connection)

        existing_admin = (
            session.query(User)
            .filter(User.role == "admin")
            .first()
        )

        if existing_admin:
            print("Admin setup is already completed.")
            print("An administrator already exists.")
            print("No new account was created.")
            return

        print("No administrator account found.")
        print("Enter the first admin details.\n")

        full_name = get_required_input("Full Name: ")
        email = get_valid_email()
        phone = get_valid_phone()

        existing_email = (
            session.query(User)
            .filter(User.email == email)
            .first()
        )

        if existing_email:
            print("\nError: This email is already registered.")
            print("Use a different email address.")
            return

        password = get_valid_password()

        print("\nCreating administrator account...")

        # Never store the original password.
        encrypted_password = hash_password(password)

        admin = User(
            full_name=full_name,
            email=email,
            phone=phone,
            hashed_password=encrypted_password,
            role="admin"
        )

        session.add(admin)
        session.commit()

        print("\n====================================")
        print(" ADMIN REGISTERED SUCCESSFULLY")
        print("====================================")
        print(f"Admin Name : {admin.full_name}")
        print(f"Admin Email: {admin.email}")
        print(f"Admin ID   : {admin.id}")
        print("Role       : admin")
        print("\nYou can now log in through the Admin Portal.")

    except IntegrityError:
        if session is not None:
            session.rollback()

        print("\nError: Email already exists or database constraint failed.")

    except SQLAlchemyError as error:
        if session is not None:
            session.rollback()

        print("\nDatabase error during admin setup.")
        print(type(error).__name__)

    except KeyboardInterrupt:
        if session is not None:
            session.rollback()

        print("\nAdmin setup cancelled.")

    finally:
        if session is not None:
            session.close()

        if connection is not None:
            if lock_acquired:
                try:
                    connection.execute(
                        text("SELECT RELEASE_LOCK(:name)"),
                        {"name": LOCK_NAME}
                    )
                except SQLAlchemyError:
                    pass

            connection.close()


if __name__ == "__main__":
    main()
