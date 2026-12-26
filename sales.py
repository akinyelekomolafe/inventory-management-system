
from database import connect_db
from contextlib import closing


def record_sale(product_id, quantity_sold):

    # Validate product ID
    if not isinstance(product_id, int) or isinstance(product_id, bool):
        raise TypeError("Product ID must be an integer")

    if product_id <= 0:
        raise ValueError("Product ID must be greater than zero")

    # Validate quantity sold
    if not isinstance(quantity_sold, int) or isinstance(quantity_sold, bool):
        raise TypeError("Quantity sold must be an integer")

    if quantity_sold <= 0:
        raise ValueError("Quantity sold must be greater than zero")

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT price, quantity FROM products WHERE product_id = ?",
            (product_id,)
        )

        product = cursor.fetchone()

        if product is None:
            raise ValueError("Product does not exist")

        price, available_stock = product

        if quantity_sold > available_stock:
            raise ValueError("Insufficient stock")

        total_amount = price * quantity_sold

        cursor.execute(
            """
            UPDATE products
            SET quantity = quantity - ?
            WHERE product_id = ? AND quantity >= ?
            """,
            (quantity_sold, product_id, quantity_sold)
        )

        if cursor.rowcount == 0:
            raise ValueError("Unable to update stock")

        cursor.execute(
            """
            INSERT INTO sales (product_id, quantity_sold, unit_price, total_amount)
            VALUES (?, ?, ?, ?)
            """,
            (product_id, quantity_sold, price, total_amount)
        )

        connection.commit()


        return {
            "sale_id": cursor.lastrowid,
            "total_amount": total_amount
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_sales():
    with closing(connect_db()) as connection:
        return connection.execute(
            "SELECT * FROM sales"
        ).fetchall()


def get_sale_by_id(sale_id):

    if not isinstance(sale_id, int) or isinstance(sale_id, bool):
        raise TypeError("Sale ID must be an integer")

    if sale_id <= 0:
        raise ValueError("Sale ID must be greater than zero")

    with closing(connect_db()) as connection:
        sale = connection.execute(
            "SELECT * FROM sales WHERE sale_id = ?",
            (sale_id,)
        ).fetchone()

    return sale


def get_sales_by_product(product_id):

    if not isinstance(product_id, int) or isinstance(product_id, bool):
        raise TypeError("Product ID must be an integer")

    if product_id <= 0:
        raise ValueError("Product ID must be greater than zero")

    with closing(connect_db()) as connection:
        sales = connection.execute(
            "SELECT * FROM sales WHERE product_id = ?",
            (product_id,)
        ).fetchall()

    return sales


def get_total_revenue():

    with closing(connect_db()) as connection:
        total_revenue = connection.execute(
            "SELECT SUM(total_amount) FROM sales"
        ).fetchone()[0] or 0

    return total_revenue


if __name__ == "__main__":

    print("All sales:")
    print(get_sales())

    print("\nSale with ID 1:")
    print(get_sale_by_id(1))

    print("\nSales for product ID 1:")
    print(get_sales_by_product(1))

    print("\nTotal revenue:")
    print(get_total_revenue())

