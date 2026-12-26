
from database import connect_db
from contextlib import closing


def get_inventory_value():

    with closing(connect_db()) as connection:
        inventory_value = connection.execute(
            "SELECT SUM(price * quantity) FROM products"
        ).fetchone()[0] or 0

    return inventory_value


def get_low_stock_products():

    with closing(connect_db()) as connection:
        low_stock_products = connection.execute(
            "SELECT * FROM products WHERE quantity <= 5"
        ).fetchall()

    return low_stock_products


def get_best_selling_products():

    with closing(connect_db()) as connection:
        best_selling_products = connection.execute("""
            SELECT
                products.product_id,
                products.product_name,
                SUM(sales.quantity_sold) AS total_sold
            FROM products
            JOIN sales
            ON products.product_id = sales.product_id
            GROUP BY products.product_id
            ORDER BY total_sold DESC
            LIMIT 5
        """).fetchall()

    return best_selling_products


def get_revenue_by_product():

    with closing(connect_db()) as connection:
        revenue_by_product = connection.execute("""
            SELECT
                products.product_id,
                products.product_name,
                SUM(sales.total_amount) AS total_revenue
            FROM products
            JOIN sales
            ON products.product_id = sales.product_id
            GROUP BY products.product_id
            ORDER BY total_revenue DESC
        """).fetchall()

    return revenue_by_product


if __name__ == "__main__":

    print("Inventory value:")
    print(get_inventory_value())

    print("\nLow stock products:")
    print(get_low_stock_products())

    print("\nBest selling products:")
    print(get_best_selling_products())

    print("\nRevenue by product:")
    print(get_revenue_by_product())




