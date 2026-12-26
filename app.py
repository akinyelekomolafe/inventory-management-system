import sqlite3
from flask import Flask, render_template, request, redirect, url_for
from database import create_tables

from reports import (
    get_inventory_value,
    get_low_stock_products,
    get_best_selling_products,
    get_revenue_by_product
)

from sales import get_total_revenue, get_sales, record_sale

from products import (
    get_products,
    add_product,
    get_product_by_id,
    update_product,
    delete_product,
    search_products
)

from suppliers import get_suppliers, add_supplier


app = Flask(__name__)


@app.route("/")
def home():
    return "Inventory Management System is running!"


@app.route("/products")
def products_page():

    search_query = request.args.get("search", "").strip()

    if search_query:
        all_products = search_products(search_query)
    else:
        all_products = get_products()

    return render_template(
        "products.html",
        products=all_products,
        search_query=search_query
    )


@app.route("/dashboard")
def dashboard():

    total_products = len(get_products())
    inventory_value = get_inventory_value()
    total_revenue = get_total_revenue()
    low_stock_count = len(get_low_stock_products())

    return render_template(
        "dashboard.html",
        total_products=total_products,
        inventory_value=inventory_value,
        total_revenue=total_revenue,
        low_stock_count=low_stock_count
    )


@app.route("/add-product", methods=["GET", "POST"])
def add_product_page():

    error = None
    suppliers = get_suppliers()

    if request.method == "POST":

        try:
            product_name = request.form["product_name"]
            price = float(request.form["price"])
            quantity = int(request.form["quantity"])
            supplier_id = int(request.form["supplier_id"])

            add_product(product_name, price, quantity, supplier_id)

            return redirect(url_for("products_page"))

        except (ValueError, TypeError) as e:
            error = str(e)

    return render_template(
        "add_product.html",
        error=error,
        suppliers=suppliers
    )


@app.route("/edit-product/<int:product_id>", methods=["GET", "POST"])
def edit_product_page(product_id):

    product = get_product_by_id(product_id)

    if product is None:
        return "Product not found", 404

    error = None

    if request.method == "POST":
        try:
            product_name = request.form["product_name"]
            price = float(request.form["price"])
            quantity = int(request.form["quantity"])

            update_product(product_id, product_name, price, quantity)

            return redirect(url_for("products_page"))

        except (ValueError, TypeError) as e:
            error = str(e)

    return render_template(
        "edit_product.html",
        product=product,
        error=error
    )


@app.route("/delete-product/<int:product_id>", methods=["POST"])
def delete_product_page(product_id):

    try:
        delete_product(product_id)
        return redirect(url_for("products_page"))

    except sqlite3.IntegrityError:
        return (
            "Cannot delete this product because it has recorded sales.",
            409
        )

    except ValueError as e:
        return str(e), 404


@app.route("/suppliers")
def suppliers_page():

    all_suppliers = get_suppliers()

    return render_template(
        "suppliers.html",
        suppliers=all_suppliers
    )


@app.route("/add-supplier", methods=["GET", "POST"])
def add_supplier_page():

    error = None

    if request.method == "POST":

        try:
            supplier_name = request.form["supplier_name"]
            contact = request.form["contact"]
            email = request.form["email"]

            add_supplier(supplier_name, contact, email)

            return redirect(url_for("suppliers_page"))

        except ValueError as e:
            error = str(e)

    return render_template(
        "add_supplier.html",
        error=error
    )


@app.route("/sales")
def sales_page():

    all_sales = get_sales()

    return render_template(
        "sales.html",
        sales=all_sales
    )


@app.route("/record-sale", methods=["GET", "POST"])
def record_sale_page():

    error = None
    products = get_products()

    if request.method == "POST":

        try:
            product_id = int(request.form["product_id"])
            quantity_sold = int(request.form["quantity_sold"])

            record_sale(product_id, quantity_sold)

            return redirect(url_for("sales_page"))

        except (ValueError, TypeError) as e:
            error = str(e)

    return render_template(
        "record_sale.html",
        error=error,
        products=products
    )


@app.route("/reports")
def reports_page():

    best_selling_products = get_best_selling_products()
    revenue_by_product = get_revenue_by_product()
    low_stock_products = get_low_stock_products()

    return render_template(
        "reports.html",
        best_selling_products=best_selling_products,
        revenue_by_product=revenue_by_product,
        low_stock_products=low_stock_products
    )

























































































if __name__ == "__main__":
    app.run(debug=True)
