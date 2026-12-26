# Inventory Management System

A web-based inventory management application built with **Python, Flask and SQLite**. The application provides a centralised interface for managing products, suppliers, sales transactions and inventory reports.

## Features

- **Dashboard:** View inventory statistics, total inventory value, revenue and low-stock alerts.
- **Product Management:** Add, view, search, edit and delete products.
- **Supplier Management:** Register and manage supplier information.
- **Sales Management:** Record sales transactions and automatically deduct sold quantities from available stock.
- **Inventory Reports:** View total revenue, best-selling products and low-stock products.
- **Input Validation:** Validate inputs and prevent invalid inventory operations.
- **Database Management:** Relational data storage using SQLite and foreign-key constraints.
- **Automated Testing:** Unit tests covering product, supplier and sales operations, including transaction rollback.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Flask | Web framework |
| SQLite | Database |
| HTML | Page structure |
| CSS | Styling |
| Jinja2 | Template rendering |
| Pytest | Automated testing |

## Project Structure

```text
inventory-app/
│
├── app.py
├── database.py
├── products.py
├── suppliers.py
├── sales.py
├── reports.py
│
├── database/
├── templates/
├── static/
├── tests/
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/akinyelekomolafe/inventory-management-system.git
cd inventory-management-system
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## Running Tests

The project uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

The current test suite contains **49 passing tests** covering product, supplier and sales functionality.

## Database

The application uses SQLite for persistent data storage.

The database manages three main entities:

- Suppliers
- Products
- Sales

Foreign-key relationships maintain data integrity between related records.

## Future Improvements

- User authentication and authorisation.
- Product categories.
- Exportable inventory and sales reports.
- Improved dashboard analytics.
- Deployment to a cloud hosting platform.

## Author

**Akinyele Komolafe**

[GitHub Profile](https://github.com/akinyelekomolafe)

---

*Developed as a software development portfolio project.*