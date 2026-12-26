
from database import connect_db
from contextlib import closing


def add_product(product_name, price, quantity, supplier_id):

    # Validate product name
    if not isinstance(product_name, str):
        raise TypeError("Product name must be a string")

    product_name = product_name.strip()

    if not product_name:
        raise ValueError("Product name cannot be empty")

    # Validate price
    if not isinstance(price, (int, float)) or isinstance(price, bool):
        raise TypeError("Price must be a number")

    if price <= 0:
        raise ValueError("Price must be greater than zero")

    # Validate quantity
    if not isinstance(quantity, int) or isinstance(quantity, bool):
        raise TypeError("Quantity must be an integer")

    if quantity < 0:
        raise ValueError("Quantity cannot be negative")

    # Validate supplier ID
    if not isinstance(supplier_id, int) or isinstance(supplier_id, bool):
        raise TypeError("Supplier ID must be an integer")

    if supplier_id <= 0:
        raise ValueError("Supplier ID must be greater than zero")

    with closing(connect_db()) as connection:
        try:
            cursor = connection.cursor()

            # Check whether supplier exists
            cursor.execute(
                "SELECT * FROM suppliers WHERE supplier_id = ?",
                (supplier_id,)
            )

            if cursor.fetchone() is None:
                raise ValueError("Supplier does not exist")

            # Insert product
            cursor.execute(
                """
                INSERT INTO products (product_name, price, quantity, supplier_id)
                VALUES (?, ?, ?, ?)
                """,
                (product_name, price, quantity, supplier_id)
            )

            connection.commit()

        except Exception:
            connection.rollback()
            raise


def get_products():

    with closing(connect_db()) as connection:
        products = connection.execute(
            "SELECT * FROM products"
        ).fetchall()

    return products


def get_product_by_id(product_id):

    if not isinstance(product_id, int) or isinstance(product_id, bool):
        raise TypeError("Product ID must be an integer")

    if product_id <= 0:
        raise ValueError("Product ID must be greater than zero")

    with closing(connect_db()) as connection:
        product = connection.execute(
            "SELECT * FROM products WHERE product_id = ?",
            (product_id,)
        ).fetchone()

    return product


def update_product(product_id, new_product_name, new_price, new_quantity):

    # Validate product ID
    if not isinstance(product_id, int) or isinstance(product_id, bool):
        raise TypeError("Product ID must be an integer")

    if product_id <= 0:
        raise ValueError("Product ID must be greater than zero")

    # Validate product name
    if not isinstance(new_product_name, str):
        raise TypeError("Product name must be a string")

    new_product_name = new_product_name.strip()

    if not new_product_name:
        raise ValueError("Product name cannot be empty")

    # Validate price
    if not isinstance(new_price, (int, float)) or isinstance(new_price, bool):
        raise TypeError("Price must be a number")

    if new_price <= 0:
        raise ValueError("Price must be greater than zero")

    # Validate quantity
    if not isinstance(new_quantity, int) or isinstance(new_quantity, bool):
        raise TypeError("Quantity must be an integer")

    if new_quantity < 0:
        raise ValueError("Quantity cannot be negative")

    with closing(connect_db()) as connection:
        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                UPDATE products
                SET product_name = ?, price = ?, quantity = ?
                WHERE product_id = ?
                """,
                (new_product_name, new_price, new_quantity, product_id)
            )

            if cursor.rowcount == 0:
                raise ValueError("Product does not exist")

            connection.commit()

        except Exception:
            connection.rollback()
            raise


def delete_product(product_id):

    if not isinstance(product_id, int) or isinstance(product_id, bool):
        raise TypeError("Product ID must be an integer")

    if product_id <= 0:
        raise ValueError("Product ID must be greater than zero")

    with closing(connect_db()) as connection:
        try:
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM products WHERE product_id = ?",
                (product_id,)
            )

            if cursor.rowcount == 0:
                raise ValueError("Product does not exist")

            connection.commit()

        except Exception:
            connection.rollback()
            raise


def search_products(search_term):

    if not isinstance(search_term, str):
        raise TypeError("Search term must be a string")

    search_term = search_term.strip()

    if not search_term:
        raise ValueError("Search term cannot be empty")

    search_pattern = f"%{search_term}%"

    with closing(connect_db()) as connection:
        products = connection.execute(
            "SELECT * FROM products WHERE product_name LIKE ?",
            (search_pattern,)
        ).fetchall()

    return products


# Testing block
if __name__ == "__main__":

    print("All products:")
    print(get_products())

    print("\nProduct with ID 1:")
    print(get_product_by_id(1))

    print("\nSearch results:")
    print(search_products("Mouse"))