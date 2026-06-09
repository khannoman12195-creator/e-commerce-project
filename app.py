from flask import Flask, render_template, request
from models import db, User, Category, Product, Cart, Order

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://postgres:root@localhost:5432/ecommerce_db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return """
    <h1>E-Commerce Project</h1>

    <a href='/products'>View Products</a><br><br>

    <a href='/cart'>View Cart</a><br><br>

    <a href='/signup'>User Signup</a><br><br>

    <a href='/login'>User Login</a><br><br>

    <a href='/add-product'>Add Product</a><br><br>

    <a href='/add-category'>Add Category</a>
    """


# USER SIGNUP
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        user = User(
            name=name,
            email=email,
            password=password
        )

        db.session.add(user)
        db.session.commit()

        return "User Registered Successfully"

    return render_template("signup.html")


# USER LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:
            return "Login Successful"

        return "Invalid Email or Password"

    return render_template("login.html")


# ADD CATEGORY
@app.route("/add-category", methods=["GET", "POST"])
def add_category():

    if request.method == "POST":

        name = request.form["name"]

        category = Category(name=name)

        db.session.add(category)
        db.session.commit()

    return render_template("add_category.html")


# ADD PRODUCT
@app.route("/add-product", methods=["GET", "POST"])
def add_product():

    if request.method == "POST":

        name = request.form["name"]
        price = float(request.form["price"])
        quantity = int(request.form["quantity"])
        description = request.form["description"]
        image = request.form["image"]
        category_id = int(request.form["category_id"])

        product = Product(
            name=name,
            price=price,
            quantity=quantity,
            description=description,
            image=image,
            category_id=category_id
        )

        db.session.add(product)
        db.session.commit()

    return render_template("add_product.html")


# PRODUCT LIST + SEARCH + FILTER
@app.route("/products")
def products():

    search = request.args.get("search")
    category = request.args.get("category")

    products = Product.query

    if search:
        products = products.filter(
            Product.name.ilike(f"%{search}%")
        )

    if category:
        products = products.filter(
            Product.category_id == int(category)
        )

    products = products.all()

    return render_template(
        "products.html",
        products=products
    )


# ADD TO CART
@app.route("/add-to-cart", methods=["POST"])
def add_to_cart():

    product_id = int(request.form["product_id"])

    cart_item = Cart(
        user_id=1,
        product_id=product_id,
        quantity=1
    )

    db.session.add(cart_item)
    db.session.commit()

    return "Product Added To Cart Successfully"


# VIEW CART
# VIEW CART
@app.route("/cart")
def cart():

    cart_items = Cart.query.all()

    total = 0

    for item in cart_items:
        total += item.product.price * item.quantity

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )


# CHECKOUT
@app.route("/checkout", methods=["GET", "POST"])
def checkout():

    if request.method == "POST":

        address = request.form["address"]

        cart_items = Cart.query.all()

        total = 0

        for item in cart_items:
            total += item.product.price * item.quantity

        order = Order(
            user_id=1,
            total_amount=total,
            address=address
        )

        db.session.add(order)
        db.session.commit()

        return "Order Placed Successfully"

    return render_template("checkout.html")

# MY ORDERS
@app.route("/orders")
def orders():

    orders = Order.query.all()

    return render_template(
        "orders.html",
        orders=orders
    )

# UPDATE ORDER STATUS
# UPDATE ORDER STATUS
@app.route("/update-order-status/<int:order_id>", methods=["POST"])
def update_order_status(order_id):

    print("===== DEBUG =====")
    print("Order ID:", order_id)
    print("Status:", request.form.get("status"))

    order = Order.query.get(order_id)

    if order:
        order.status = request.form.get("status")
        db.session.commit()
        print("Updated!")

    return "Order Status Updated Successfully"


if __name__ == "__main__":
    app.run(debug=True)