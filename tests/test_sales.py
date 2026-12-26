
import sqlite3
import pytest
import sales


@pytest.fixture
def test_db(tmp_path, monkeypatch):

    db_path = tmp_path / "test_sales.db"

    def test_connect_db():
        connection = sqlite3.connect(db_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    monkeypatch.setattr(sales, "connect_db", test_connect_db)

    connection = test_connect_db()

    connection.execute("""
        CREATE TABLE suppliers (
            supplier_id INTEGER PRIMARY KEY,
            supplier_name TEXT NOT NULL UNIQUE,
            contact TEXT,
            email TEXT
        )
    """)

    connection.execute("""
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            price REAL CHECK (price > 0),
            quantity INTEGER CHECK (quantity >= 0),
            supplier_id INTEGER,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
        )
    """)

    connection.execute("""
        CREATE TABLE sales (
            sale_id INTEGER PRIMARY KEY,
            product_id INTEGER NOT NULL,
            quantity_sold INTEGER NOT NULL CHECK (quantity_sold > 0),
            unit_price REAL NOT NULL CHECK (unit_price > 0),
            total_amount REAL NOT NULL CHECK (total_amount > 0),
            sale_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)

    connection.execute("""
        INSERT INTO suppliers (supplier_id, supplier_name)
        VALUES (1, 'Test Supplier')
    """)

    connection.execute("""
        INSERT INTO products (
            product_id, product_name, price, quantity, supplier_id
        )
        VALUES (1, 'Test Keyboard', 12000, 10, 1)
    """)

    connection.commit()
    connection.close()



# 1. Successful sale recording

def test_record_sale_success(test_db):

    result = sales.record_sale(1, 3)

    assert result["sale_id"] == 1
    assert result["total_amount"] == 36000

    connection = sales.connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT quantity FROM products WHERE product_id = ?",
            (1,)
        )

        remaining_stock = cursor.fetchone()[0]

        assert remaining_stock == 7

        cursor.execute("SELECT * FROM sales")
        recorded_sales = cursor.fetchall()

        assert len(recorded_sales) == 1
        assert recorded_sales[0][2] == 3
        assert recorded_sales[0][3] == 12000
        assert recorded_sales[0][4] == 36000

    finally:
        connection.close()


# 2. Invalid product ID type

def test_record_sale_invalid_product_id_type(test_db):

    with pytest.raises(TypeError):
        sales.record_sale("1", 2)


# 3. Non-positive product ID

def test_record_sale_invalid_product_id(test_db):

    with pytest.raises(ValueError):
        sales.record_sale(0, 2)


# 4. Product does not exist

def test_record_sale_product_not_found(test_db):

    with pytest.raises(ValueError, match="Product does not exist"):
        sales.record_sale(999, 2)


# 5. Invalid quantity type

def test_record_sale_invalid_quantity_type(test_db):

    with pytest.raises(TypeError):
        sales.record_sale(1, "3")


# 6. Zero quantity

def test_record_sale_zero_quantity(test_db):

    with pytest.raises(ValueError):
        sales.record_sale(1, 0)


# 7. Negative quantity

def test_record_sale_negative_quantity(test_db):

    with pytest.raises(ValueError):
        sales.record_sale(1, -3)


# 8. Boolean quantity

def test_record_sale_boolean_quantity(test_db):

    with pytest.raises(TypeError):
        sales.record_sale(1, True)


# 5. Invalid quantity type

def test_record_sale_invalid_quantity_type(test_db):

    with pytest.raises(TypeError):
        sales.record_sale(1, "3")


# 6. Zero quantity

def test_record_sale_zero_quantity(test_db):

    with pytest.raises(ValueError):
        sales.record_sale(1, 0)


# 7. Negative quantity

def test_record_sale_negative_quantity(test_db):

    with pytest.raises(ValueError):
        sales.record_sale(1, -3)


# 8. Boolean quantity

def test_record_sale_boolean_quantity(test_db):

    with pytest.raises(TypeError):
        sales.record_sale(1, True)



# 9. Insufficient stock

def test_record_sale_insufficient_stock(test_db):

    with pytest.raises(ValueError, match="Insufficient stock"):
        sales.record_sale(1, 11)

    connection = sales.connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT quantity FROM products WHERE product_id = ?",
            (1,)
        )

        remaining_stock = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM sales")
        sales_count = cursor.fetchone()[0]

        assert remaining_stock == 10
        assert sales_count == 0

    finally:
        connection.close()



# 10. Retrieve sale by ID

def test_get_sale_by_id(test_db):

    result = sales.record_sale(1, 2)

    sale = sales.get_sale_by_id(result["sale_id"])

    assert sale is not None
    assert sale[0] == result["sale_id"]
    assert sale[1] == 1
    assert sale[2] == 2
    assert sale[3] == 12000
    assert sale[4] == 24000


# 11. Sale does not exist

def test_get_sale_by_id_not_found(test_db):

    sale = sales.get_sale_by_id(999)

    assert sale is None


# 12. Invalid sale ID type

def test_get_sale_by_id_invalid_type(test_db):

    with pytest.raises(TypeError):
        sales.get_sale_by_id("1")


# 13. Invalid sale ID value

def test_get_sale_by_id_invalid_value(test_db):

    with pytest.raises(ValueError):
        sales.get_sale_by_id(0)



# 14. Retrieve all sales

def test_get_sales(test_db):

    sales.record_sale(1, 2)
    sales.record_sale(1, 3)

    result = sales.get_sales()

    assert len(result) == 2

    assert result[0][1] == 1
    assert result[0][2] == 2
    assert result[0][4] == 24000

    assert result[1][1] == 1
    assert result[1][2] == 3
    assert result[1][4] == 36000



# 15. Retrieve sales by product ID

def test_get_sales_by_product(test_db):

    sales.record_sale(1, 2)
    sales.record_sale(1, 3)

    result = sales.get_sales_by_product(1)

    assert len(result) == 2

    assert result[0][1] == 1
    assert result[0][2] == 2

    assert result[1][1] == 1
    assert result[1][2] == 3


# 16. Invalid product ID type

def test_get_sales_by_product_invalid_type(test_db):

    with pytest.raises(TypeError):
        sales.get_sales_by_product("1")


# 17. Invalid product ID value

def test_get_sales_by_product_invalid_value(test_db):

    with pytest.raises(ValueError):
        sales.get_sales_by_product(0)


# 18. No sales for product

def test_get_sales_by_product_no_sales(test_db):

    result = sales.get_sales_by_product(1)

    assert result == []


# 19. Calculate total revenue

def test_get_total_revenue(test_db):

    sales.record_sale(1, 2)
    sales.record_sale(1, 3)

    result = sales.get_total_revenue()

    assert result == 60000


# 20. No sales recorded

def test_get_total_revenue_no_sales(test_db):

    result = sales.get_total_revenue()

    assert result == 0



# 21. Rollback when sale insertion fails

def test_record_sale_rollback(test_db):

    connection = sales.connect_db()

    try:
        connection.execute("""
            CREATE TRIGGER prevent_sale_insert
            BEFORE INSERT ON sales
            BEGIN
                SELECT RAISE(ABORT, 'Sale insertion failed');
            END
        """)

        connection.commit()

    finally:
        connection.close()

    with pytest.raises(sqlite3.IntegrityError):
        sales.record_sale(1, 3)

    connection = sales.connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT quantity FROM products WHERE product_id = 1"
        )

        remaining_stock = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM sales")
        sales_count = cursor.fetchone()[0]

        assert remaining_stock == 10
        assert sales_count == 0

    finally:
        connection.close()
