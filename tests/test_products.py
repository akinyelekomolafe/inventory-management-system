import sqlite3
import pytest
import products


@pytest.fixture
def test_db(tmp_path, monkeypatch):

    db_path = tmp_path / "test_inventory.db"

    def test_connect_db():
        connection = sqlite3.connect(db_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    monkeypatch.setattr(products, "connect_db", test_connect_db)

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
            price REAL CHECK(price > 0),
            quantity INTEGER CHECK(quantity >= 0),
            supplier_id INTEGER,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
        )
    """)

    connection.execute("""
        CREATE TABLE sales (
            sale_id INTEGER PRIMARY KEY,
            product_id INTEGER NOT NULL,
            quantity_sold INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_amount REAL NOT NULL,
            sale_date TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)

    connection.execute("""
        INSERT INTO suppliers (supplier_id, supplier_name)
        VALUES (1, 'Test Supplier')
    """)

    connection.commit()
    connection.close()

def test_add_product_success(test_db):

    products.add_product("Wireless Mouse", 18000, 10, 1)

    result = products.get_products()

    assert len(result) == 1
    assert result[0][1] == "Wireless Mouse"
    assert result[0][2] == 18000
    assert result[0][3] == 10
    assert result[0][4] == 1


def test_add_product_empty_name(test_db):

    with pytest.raises(ValueError, match="Product name cannot be empty"):
        products.add_product("", 5000, 10, 1)

def test_add_product_negative_price(test_db):

    with pytest.raises(ValueError, match="Price must be greater than zero"):
        products.add_product("Wireless Mouse", -5000, 10, 1)

def test_add_product_negative_quantity(test_db):

    with pytest.raises(ValueError, match="Quantity cannot be negative"):
        products.add_product("Wireless Mouse", 5000, -10, 1)


def test_add_product_invalid_supplier(test_db):

    with pytest.raises(ValueError, match="Supplier does not exist"):
        products.add_product("Wireless Mouse", 5000, 10, 999)


def test_get_product_by_id(test_db):

    products.add_product("Wireless Mouse", 18000, 10, 1)

    result = products.get_product_by_id(1)

    assert result is not None
    assert result[0] == 1
    assert result[1] == "Wireless Mouse"
    assert result[2] == 18000
    assert result[3] == 10
    assert result[4] == 1

def test_get_product_by_id_not_found(test_db):

    result = products.get_product_by_id(999)

    assert result is None

def test_update_product_success(test_db):

    products.add_product("Wireless Mouse", 18000, 10, 1)

    products.update_product(1, "Gaming Mouse", 20000, 15)

    result = products.get_product_by_id(1)

    assert result[1] == "Gaming Mouse"
    assert result[2] == 20000
    assert result[3] == 15

def test_update_product_not_found(test_db):

    with pytest.raises(ValueError, match="Product does not exist"):
        products.update_product(999, "Gaming Mouse", 20000, 15)


def test_update_product_empty_name(test_db):

    products.add_product("Wireless Mouse", 18000, 10, 1)

    with pytest.raises(ValueError, match="Product name cannot be empty"):
        products.update_product(1, "", 20000, 15)

def test_update_product_negative_price(test_db):

    products.add_product("Wireless Mouse", 18000, 10, 1)

    with pytest.raises(ValueError, match="Price must be greater than zero"):
        products.update_product(1, "Gaming Mouse", -20000, 15)

def test_update_product_negative_quantity(test_db):

    products.add_product("Wireless Mouse", 18000, 10, 1)

    with pytest.raises(ValueError, match="Quantity cannot be negative"):
        products.update_product(1, "Gaming Mouse", 20000, -5)

def test_delete_product_success(test_db):

    products.add_product("Wireless Mouse", 18000, 10, 1)

    products.delete_product(1)

    result = products.get_product_by_id(1)

    assert result is None


def test_delete_product_not_found(test_db):

    with pytest.raises(ValueError, match="Product does not exist"):
        products.delete_product(999)


def test_search_products(test_db):

    products.add_product("Wireless Mouse", 18000, 10, 1)
    products.add_product("USB-C Cable", 5000, 20, 1)

    result = products.search_products("Mouse")

    assert len(result) == 1
    assert result[0][1] == "Wireless Mouse"

def test_search_products_no_match(test_db):

    products.add_product("Wireless Mouse", 18000, 10, 1)

    result = products.search_products("Keyboard")

    assert len(result) == 0

def test_add_product_zero_quantity(test_db):

    products.add_product("Wireless Mouse", 18000, 0, 1)

    result = products.get_product_by_id(1)

    assert result[3] == 0



