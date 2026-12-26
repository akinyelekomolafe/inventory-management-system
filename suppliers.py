
from database import connect_db
from contextlib import closing
import re


def add_supplier(supplier_name, contact, email):

    # Validate supplier name
    if not isinstance(supplier_name, str):
        raise TypeError("Supplier name must be a string")

    supplier_name = supplier_name.strip()

    if not supplier_name:
        raise ValueError("Supplier name cannot be empty")

    # Validate contact
    if contact is not None:
        if not isinstance(contact, str):
            raise TypeError("Contact must be a string")

        contact = contact.strip()

        if contact and not contact.isdigit():
            raise ValueError("Contact must contain only digits")

        if not contact:
            contact = None

    # Validate email
    if email is not None:
        if not isinstance(email, str):
            raise TypeError("Email must be a string")

        email = email.strip()

        if not email:
            email = None
        elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise ValueError("Invalid email address")

    with closing(connect_db()) as connection:
        try:
            cursor = connection.cursor()

            # Check for duplicate supplier name
            cursor.execute(
                "SELECT * FROM suppliers WHERE LOWER(supplier_name) = LOWER(?)",
                (supplier_name,)
            )

            if cursor.fetchone():
                raise ValueError("Supplier already exists")

            # Check for duplicate email
            if email is not None:
                cursor.execute(
                    "SELECT * FROM suppliers WHERE LOWER(email) = LOWER(?)",
                    (email,)
                )

                if cursor.fetchone():
                    raise ValueError("Email address is already registered")

            # Insert supplier
            cursor.execute(
                """
                INSERT INTO suppliers (supplier_name, contact, email)
                VALUES (?, ?, ?)
                """,
                (supplier_name, contact, email)
            )

            connection.commit()

        except Exception:
            connection.rollback()
            raise


def get_suppliers():

    with closing(connect_db()) as connection:
        suppliers = connection.execute(
            "SELECT * FROM suppliers"
        ).fetchall()

    return suppliers


if __name__ == "__main__":

    print("All suppliers:")

    suppliers = get_suppliers()

    for supplier in suppliers:
        print(supplier)
