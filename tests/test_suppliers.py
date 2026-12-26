
import sqlite3
import pytest
import suppliers


@pytest.fixture
def test_db(tmp_path, monkeypatch):

    db_path = tmp_path / "test_suppliers.db"

    def test_connect_db():
        connection = sqlite3.connect(db_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    monkeypatch.setattr(suppliers, "connect_db", test_connect_db)

    connection = test_connect_db()

    connection.execute("""
        CREATE TABLE suppliers (
            supplier_id INTEGER PRIMARY KEY,
            supplier_name TEXT NOT NULL UNIQUE COLLATE NOCASE,
            contact TEXT,
            email TEXT UNIQUE COLLATE NOCASE
        )
    """)

    connection.commit()
    connection.close()


# 1. Successful supplier creation

def test_add_supplier_success(test_db):

    suppliers.add_supplier(
        "TechWorld Ltd",
        "08012345678",
        "techworld@example.com"
    )

    result = suppliers.get_suppliers()

    assert len(result) == 1
    assert result[0][1] == "TechWorld Ltd"
    assert result[0][2] == "08012345678"
    assert result[0][3] == "techworld@example.com"


# 2. Empty supplier name

def test_add_supplier_empty_name(test_db):

    with pytest.raises(ValueError):
        suppliers.add_supplier(
            "",
            "08012345678",
            "techworld@example.com"
        )


# 3. Supplier name containing only spaces

def test_add_supplier_whitespace_name(test_db):

    with pytest.raises(ValueError):
        suppliers.add_supplier(
            "   ",
            "08012345678",
            "techworld@example.com"
        )


# 4. Invalid email format

def test_add_supplier_invalid_email(test_db):

    with pytest.raises(ValueError):
        suppliers.add_supplier(
            "TechWorld Ltd",
            "08012345678",
            "invalid-email"
        )


# 5. Duplicate supplier name

def test_add_supplier_duplicate_name(test_db):

    suppliers.add_supplier(
        "TechWorld Ltd",
        "08012345678",
        "techworld@example.com"
    )

    with pytest.raises(ValueError):
        suppliers.add_supplier(
            "TechWorld Ltd",
            "08098765432",
            "another@example.com"
        )


# 6. Duplicate supplier name with different casing

def test_add_supplier_duplicate_name_case_insensitive(test_db):

    suppliers.add_supplier(
        "TechWorld Ltd",
        "08012345678",
        "techworld@example.com"
    )

    with pytest.raises(ValueError):
        suppliers.add_supplier(
            "TECHWORLD LTD",
            "08098765432",
            "another@example.com"
        )


# 7. Duplicate email

def test_add_supplier_duplicate_email(test_db):

    suppliers.add_supplier(
        "TechWorld Ltd",
        "08012345678",
        "techworld@example.com"
    )

    with pytest.raises(ValueError):
        suppliers.add_supplier(
            "Global Tech",
            "08098765432",
            "techworld@example.com"
        )


# 8. Duplicate email with different casing

def test_add_supplier_duplicate_email_case_insensitive(test_db):

    suppliers.add_supplier(
        "TechWorld Ltd",
        "08012345678",
        "techworld@example.com"
    )

    with pytest.raises(ValueError):
        suppliers.add_supplier(
            "Global Tech",
            "08098765432",
            "TECHWORLD@EXAMPLE.COM"
        )


# 9. Invalid contact number

def test_add_supplier_invalid_contact(test_db):

    with pytest.raises(ValueError):
        suppliers.add_supplier(
            "TechWorld Ltd",
            "invalid-number",
            "techworld@example.com"
        )


# 10. Successful retrieval of multiple suppliers

def test_get_suppliers(test_db):

    suppliers.add_supplier(
        "TechWorld Ltd",
        "08012345678",
        "techworld@example.com"
    )

    suppliers.add_supplier(
        "Global Tech",
        "08055551234",
        "globaltech@example.com"
    )

    result = suppliers.get_suppliers()

    assert len(result) == 2
    assert result[0][1] == "TechWorld Ltd"
    assert result[1][1] == "Global Tech"


# 11. Optional contact and email

def test_add_supplier_optional_fields(test_db):

    suppliers.add_supplier("PrimeTech Supplies", "", "")

    result = suppliers.get_suppliers()

    assert len(result) == 1
    assert result[0][1] == "PrimeTech Supplies"
