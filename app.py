from flask import Flask, render_template, request, jsonify, redirect, session
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

from ml.recommendation import recommend_products
from ml.sales_prediction import get_sales_summary
from ml.forecasting import train_sales_model, predict_next_7_days

from database.db import (
    init_db,
    save_vehicle,
    get_compatible_parts,
    add_to_cart,
    get_cart_items,
    remove_from_cart,
    update_cart_quantity,
    create_users_table,
    create_user,
    get_user_by_email,
    add_cart_user_column,
    create_orders_tables,
    place_order,
    get_user_orders,
    get_order_items,
    add_user_role_column,
    make_user_admin,
    get_admin_stats,
    get_all_orders,
    update_order_status,
    get_all_users,
    add_product,
    get_all_products,
    update_product,
    delete_product
)


# ADMIN ACCESS DECORATOR

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")

        if session.get("user_role") != "admin":
            return "Access Denied: Admins Only", 403

        return f(*args, **kwargs)

    return decorated_function


app = Flask(__name__)
app.secret_key = "AutoMate_AI_Change_This_Secret_Key_2026"


# DATABASE INITIALIZATION

init_db()
create_users_table()
add_user_role_column()
add_cart_user_column()
create_orders_tables()


# HOME PAGE

@app.route("/")
def home():
    return render_template("index.html")


# ADMIN DASHBOARD WITH SALES ANALYTICS AND FORECASTING

@app.route("/admin")
@admin_required
def admin_dashboard():

    stats = get_admin_stats()
    orders = get_all_orders()
    users = get_all_users()
    sales = get_sales_summary()

    # DEFAULT FORECAST VALUES

    forecast_status = "Collecting Data"
    forecast_message = "More real sales history is required."
    forecast_mae = None
    forecast_predictions = []
    forecast_training_samples = 0
    forecast_required_samples = 14
    forecast_available_days = 0

    # RANDOM FOREST FORECASTING

    try:
        model_result = train_sales_model()

        forecast_training_samples = model_result.get(
            "training_samples", 0
        )

        forecast_required_samples = model_result.get(
            "required_samples", 14
        )

        forecast_available_days = model_result.get(
            "available_days", 0
        )

        forecast_message = model_result.get(
            "message", "Forecast is not available."
        )

        if model_result["success"]:

            forecast_status = "Model Trained"

            forecast_mae = model_result["mae"]

            forecast_predictions = predict_next_7_days(
                model_result
            )

        else:

            forecast_status = "Collecting Data"

    except Exception:

        app.logger.exception("Sales forecasting failed")

        forecast_status = "Unavailable"
        forecast_message = (
            "Unable to generate the sales forecast. "
            "Check the application logs."
        )

    return render_template(
        "admin.html",
        stats=stats,
        orders=orders,
        users=users,
        sales=sales,
        forecast_status=forecast_status,
        forecast_message=forecast_message,
        forecast_mae=forecast_mae,
        forecast_predictions=forecast_predictions,
        forecast_training_samples=forecast_training_samples,
        forecast_required_samples=forecast_required_samples,
        forecast_available_days=forecast_available_days
    )


# UPDATE ORDER STATUS

@app.route("/admin/update_order/<int:order_id>", methods=["POST"])
@admin_required
def admin_update_order(order_id):

    status = request.form.get("status", "").strip()

    if update_order_status(order_id, status):
        return redirect("/admin")

    return "Invalid order status or order not found", 400


# PRODUCT MANAGEMENT PAGE

@app.route("/admin/products")
@admin_required
def admin_products():

    products = get_all_products()

    return render_template(
        "admin_products.html",
        products=products
    )


# ADD NEW PRODUCT

@app.route("/admin/products/add", methods=["POST"])
@admin_required
def admin_add_product():

    try:
        part_name = request.form.get("part_name", "").strip()
        category = request.form.get("category", "").strip()
        brand = request.form.get("brand", "").strip()
        compatible_model = request.form.get(
            "compatible_model", ""
        ).strip()

        min_year = int(request.form.get("min_year", 0))
        max_year = int(request.form.get("max_year", 0))
        price = float(request.form.get("price", 0))
        stock = int(request.form.get("stock", -1))

        if (
            not part_name or not category or not brand
            or not compatible_model
            or min_year < 1900 or max_year < min_year
            or price <= 0 or stock < 0
        ):
            return "Invalid product details", 400

        add_product(
            part_name,
            category,
            brand,
            compatible_model,
            min_year,
            max_year,
            price,
            stock
        )

        return redirect("/admin/products")

    except (ValueError, TypeError):
        return "Please enter valid product details", 400


# UPDATE PRODUCT

@app.route("/admin/products/update/<int:product_id>", methods=["POST"])
@admin_required
def admin_update_product(product_id):

    try:
        part_name = request.form.get("part_name", "").strip()
        category = request.form.get("category", "").strip()
        brand = request.form.get("brand", "").strip()
        compatible_model = request.form.get(
            "compatible_model", ""
        ).strip()

        min_year = int(request.form.get("min_year", 0))
        max_year = int(request.form.get("max_year", 0))
        price = float(request.form.get("price", 0))
        stock = int(request.form.get("stock", -1))

        if (
            not part_name or not category or not brand
            or not compatible_model
            or min_year < 1900 or max_year < min_year
            or price <= 0 or stock < 0
        ):
            return "Invalid product details", 400

        success = update_product(
            product_id,
            part_name,
            category,
            brand,
            compatible_model,
            min_year,
            max_year,
            price,
            stock
        )

        if not success:
            return "Product not found", 404

        return redirect("/admin/products")

    except (ValueError, TypeError):
        return "Please enter valid product details", 400


# DELETE PRODUCT

@app.route("/admin/products/delete/<int:product_id>", methods=["POST"])
@admin_required
def admin_delete_product(product_id):

    success = delete_product(product_id)

    if not success:
        return "Product not found", 404

    return redirect("/admin/products")


# REGISTRATION

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or len(password) < 8:
            return render_template(
                "register.html",
                message="Enter valid details. Password must have at least 8 characters."
            )

        password_hash = generate_password_hash(password)
        success = create_user(name, email, password_hash)

        if success:
            return redirect("/login")

        return render_template(
            "register.html",
            message="This email is already registered."
        )

    return render_template("register.html")


# LOGIN

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = get_user_by_email(email)

        if user and check_password_hash(user[3], password):

            session.clear()
            session["user_id"] = user[0]
            session["user_name"] = user[1]
            session["user_role"] = user[4]

            return redirect("/")

        return render_template(
            "login.html",
            message="Invalid email or password."
        )

    return render_template("login.html")


# LOGOUT

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# SAVE VEHICLE

@app.route("/save_vehicle", methods=["POST"])
def vehicle():

    data = request.get_json()

    if not data:
        return jsonify({"message": "Invalid request"}), 400

    brand = data.get("brand")
    model = data.get("model")
    year = data.get("year")

    if not brand or not model or not year:
        return jsonify({
            "message": "Please provide all vehicle details"
        }), 400

    try:
        save_vehicle(brand, model, int(year))

    except (ValueError, TypeError):
        return jsonify({"message": "Invalid vehicle year"}), 400

    return jsonify({"message": "Vehicle saved successfully!"})


# FIND COMPATIBLE PARTS

@app.route("/compatible_parts", methods=["POST"])
def compatible_parts():

    data = request.get_json()

    if not data:
        return jsonify({"message": "Invalid request"}), 400

    brand = data.get("brand")
    model = data.get("model")
    year = data.get("year")

    if not brand or not model or not year:
        return jsonify({
            "message": "Please provide all vehicle details"
        }), 400

    try:
        parts = get_compatible_parts(brand, model, int(year))

    except (ValueError, TypeError):
        return jsonify({"message": "Invalid vehicle year"}), 400

    results = [
        {
            "id": part[0],
            "part_name": part[1],
            "category": part[2],
            "price": part[3],
            "stock": part[4]
        }
        for part in parts
    ]

    return jsonify({"parts": results})


# ADD TO CART

@app.route("/add_to_cart", methods=["POST"])
def add_cart():

    if "user_id" not in session:
        return jsonify({
            "message": "Please login to add products to your cart."
        }), 401

    data = request.get_json()

    if not data:
        return jsonify({"message": "Invalid request"}), 400

    part_id = data.get("part_id")
    quantity = data.get("quantity", 1)

    if (
        not isinstance(part_id, int)
        or not isinstance(quantity, int)
        or part_id < 1
        or quantity < 1
    ):
        return jsonify({"message": "Invalid cart details"}), 400

    add_to_cart(part_id, quantity, session["user_id"])

    return jsonify({
        "message": "Product added to your cart successfully!"
    })


# VIEW USER CART

@app.route("/cart")
def cart():

    if "user_id" not in session:
        return redirect("/login")

    items = get_cart_items(session["user_id"])
    total_price = sum(item[5] for item in items)

    return render_template(
        "cart.html",
        items=items,
        total_price=total_price
    )


# REMOVE USER CART ITEM

@app.route("/remove_from_cart/<int:cart_id>", methods=["POST"])
def remove_cart_item(cart_id):

    if "user_id" not in session:
        return redirect("/login")

    remove_from_cart(cart_id, session["user_id"])

    return redirect("/cart")


# UPDATE USER CART QUANTITY

@app.route("/update_cart/<int:cart_id>", methods=["POST"])
def update_cart(cart_id):

    if "user_id" not in session:
        return redirect("/login")

    quantity = request.form.get("quantity", type=int)

    if quantity is None or quantity < 1:
        return redirect("/cart")

    update_cart_quantity(
        cart_id,
        quantity,
        session["user_id"]
    )

    return redirect("/cart")


# PLACE ORDER

@app.route("/place_order", methods=["POST"])
def place_order_route():

    if "user_id" not in session:
        return redirect("/login")

    success, result = place_order(session["user_id"])

    if success:
        return redirect("/my_orders")

    items = get_cart_items(session["user_id"])

    return render_template(
        "cart.html",
        items=items,
        total_price=sum(item[5] for item in items),
        message=result
    )


# MY ORDERS

@app.route("/my_orders")
def my_orders():

    if "user_id" not in session:
        return redirect("/login")

    orders = get_user_orders(session["user_id"])
    order_items = {}

    for order in orders:
        order_items[order[0]] = get_order_items(order[0])

    return render_template(
        "my_orders.html",
        orders=orders,
        order_items=order_items
    )


# AI PRODUCT RECOMMENDATIONS

@app.route("/ai_recommendations", methods=["POST"])
def ai_recommendations():

    data = request.get_json()

    if not data:
        return jsonify({"message": "Invalid request"}), 400

    category = data.get("category", "Air Filter")
    brand = data.get("brand", "").strip()
    model = data.get("model", "").strip()

    if not brand or not model:
        return jsonify({"message": "Please select a vehicle"}), 400

    try:
        recommendations = recommend_products(
            category,
            brand,
            model,
            top_n=5
        )

        return jsonify({
            "recommendations": recommendations
        })

    except Exception:
        app.logger.exception("AI recommendation failed")

        return jsonify({
            "message": "Unable to generate recommendations"
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
