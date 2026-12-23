from flask import Flask, render_template, request, redirect, url_for, session, flash
from uuid import uuid4
from urllib.parse import urlparse
import os

app = Flask(__name__)
app.secret_key = os.environ.get("GROCERIO_SECRET_KEY", "dev-only-change-this-key")

# Products are stored in Python dictionaries. No SQL or database is used.
# Use a valid, product-appropriate image URL per product where available.
PRODUCTS_RAW = [
    ("Apple", "Fruits", 180, "1 kg", "Crisp, juicy apples selected for everyday snacking.", "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=700"),
    ("Banana", "Fruits", 60, "1 dozen", "Naturally sweet bananas, perfect for breakfast.", "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=700"),
    ("Mango", "Fruits", 120, "1 kg", "Seasonal-style sweet mangoes.", "https://images.unsplash.com/photo-1553279768-865429fa0078?w=700"),
    ("Orange", "Fruits", 100, "1 kg", "Fresh citrus oranges.", "https://images.unsplash.com/photo-1547514701-42782101795e?w=700"),
    ("Grapes", "Fruits", 110, "1 kg", "Fresh table grapes.", "https://images.unsplash.com/photo-1537640538966-79f369143f8f?w=700"),
    ("Pineapple", "Fruits", 85, "1 piece", "Sweet and tangy pineapple.", "https://images.unsplash.com/photo-1550258987-190a2d41a8ba?w=700"),
    ("Watermelon", "Fruits", 35, "1 kg", "Refreshing, juicy watermelon.", "https://images.unsplash.com/photo-1563114773-84221bd62daa?w=700"),
    ("Muskmelon", "Fruits", 55, "1 piece", "Fragrant and refreshing muskmelon.", "https://images.unsplash.com/photo-1571575173700-afb9492e6a50?w=700"),
    ("Papaya", "Fruits", 50, "1 kg", "Ripe papaya with a naturally sweet taste.", "https://images.unsplash.com/photo-1517282009859-f000ec3b26fe?w=700"),
    ("Pomegranate", "Fruits", 160, "1 kg", "Ruby-red pomegranate.", "https://images.unsplash.com/photo-1541344999736-83eca272f6fc?w=700"),

    ("Tomato", "Vegetables", 35, "1 kg", "Fresh red tomatoes for daily cooking.", "https://images.unsplash.com/photo-1546094096-0df4bcaaa337?w=700"),
    ("Onion", "Vegetables", 40, "1 kg", "Everyday cooking onions.", "https://images.unsplash.com/photo-1508747703725-719777637510?w=700"),
    ("Potato", "Vegetables", 32, "1 kg", "Farm-fresh potatoes.", "https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=700"),
    ("Carrot", "Vegetables", 60, "1 kg", "Crunchy orange carrots.", "https://images.unsplash.com/photo-1445282768818-728615cc910a?w=700"),
    ("Cauliflower", "Vegetables", 45, "1 piece", "Fresh cauliflower.", "https://images.unsplash.com/photo-1568584711271-6c929fb49e03?w=700"),
    ("Cucumber", "Vegetables", 35, "1 kg", "Cool and crunchy cucumber.", "https://images.unsplash.com/photo-1604977042946-1eecc30f269e?w=700"),
    ("Spinach", "Vegetables", 25, "1 bunch", "Fresh leafy spinach.", "https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=700"),
    ("Capsicum", "Vegetables", 70, "1 kg", "Fresh green capsicum.", "https://images.unsplash.com/photo-1563565375-f3fdfdbefa83?w=700"),

    ("Milk", "Dairy Products",  30, "500 ml", "Fresh toned milk.", "https://images.unsplash.com/photo-1563636619-e9143da7973b?w=700"),
    ("Curd", "Dairy Products", 35, "500 g", "Thick and creamy curd.", "https://images.unsplash.com/photo-1488477181946-6428a0291777?w=700"),
    ("Paneer", "Dairy Products", 95, "200 g", "Soft paneer for curries and snacks.", "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=700"),
    ("Butter", "Dairy Products", 58, "100 g", "Creamy table butter.", "https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d?w=700"),
    ("Cheese", "Dairy Products", 125, "200 g", "Mild cheese slices.", "https://images.unsplash.com/photo-1486297678162-eb2a19b0a32d?w=700"),
    ("Buttermilk", "Dairy Products", 20, "200 ml", "Cooling spiced buttermilk.", "https://images.unsplash.com/photo-1550583724-b2692b85b150?w=700"),

    ("Almonds", "Nuts & Dry Fruits", 250, "250 g", "Crunchy premium almonds.", "https://images.unsplash.com/photo-1508061253366-f7da158b6d46?w=700"),
    ("Cashews", "Nuts & Dry Fruits", 220, "250 g", "Whole cashew nuts.", "https://images.unsplash.com/photo-1563412885-139e4045eb0c?w=700"),
    ("Pistachios", "Nuts & Dry Fruits", 280, "250 g", "Roasted-style pistachio kernels.", "https://images.unsplash.com/photo-1528825871115-3581a5387919?w=700"),
    ("Raisins", "Nuts & Dry Fruits", 120, "250 g", "Naturally sweet dry grapes.", "https://images.unsplash.com/photo-1596591606975-97ee5cef3a1e?w=700"),
    ("Dry Grapes", "Nuts & Dry Fruits", 125, "250 g", "Sweet seedless dry grapes for snacks and sweets.", "https://images.unsplash.com/photo-1596591606975-97ee5cef3a1e?w=700"),
    ("Dates", "Nuts & Dry Fruits", 160, "250 g", "Soft sweet dates.", "https://images.unsplash.com/photo-1590080877777-1c6b7a1a7a5f?w=700"),

    ("Vanilla Ice Cream", "Ice Creams", 110, "500 ml", "Classic creamy vanilla ice cream.", "https://images.unsplash.com/photo-1501446529957-6226bd447c46?w=700"),
    ("Chocolate Ice Cream", "Ice Creams", 125, "500 ml", "Rich chocolate ice cream.", "https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=700"),
    ("Mango Ice Cream", "Ice Creams", 120, "500 ml", "Mango-flavoured frozen dessert.", "https://images.unsplash.com/photo-1497034825429-c343d7c6a68f?w=700"),
    ("Butterscotch Ice Cream", "Ice Creams", 130, "500 ml", "Butterscotch ice cream with crunchy bits.", "https://images.unsplash.com/photo-1488900128323-21503983a07e?w=700"),

    ("Turmeric Powder", "Spices & Masalas", 45, "100 g", "Aromatic turmeric powder.", "https://images.unsplash.com/photo-1615485500704-8e990f9900f5?w=700"),
    ("Chilli Powder", "Spices & Masalas", 55, "100 g", "Bright red chilli powder.", "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=700"),
    ("Coriander Powder", "Spices & Masalas", 40, "100 g", "Freshly ground coriander powder.", "https://images.unsplash.com/photo-1599909533730-f9d5f3b4f2c7?w=700"),
    ("Cumin Seeds", "Spices & Masalas", 35, "100 g", "Whole cumin seeds.", "https://images.unsplash.com/photo-1603905179139-d6f7a9a3c3b5?w=700"),
    ("Garam Masala", "Spices & Masalas", 65, "100 g", "Balanced Indian garam masala.", "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=700"),

    ("Ponni Rice", "Rice & Grains", 320, "5 kg", "Everyday Ponni rice.", "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=700"),
    ("Basmati Rice", "Rice & Grains", 180, "1 kg", "Long-grain aromatic basmati rice.", "https://images.unsplash.com/photo-1516684732162-798a0062be99?w=700"),
    ("Idli Rice", "Rice & Grains", 75, "1 kg", "Rice suitable for soft idlis.", "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=700"),
    ("Ragi", "Rice & Grains", 65, "1 kg", "Nutritious whole ragi.", "https://images.unsplash.com/photo-1601593768795-5d1d8a3f2b0f?w=700"),

    ("Toor Dal", "Dals & Pulses", 145, "1 kg", "Daily-use toor dal.", "https://images.unsplash.com/photo-1515543904379-3d757e?w=700"),
    ("Urad Dal", "Dals & Pulses", 125, "1 kg", "Whole white urad dal.", "https://images.unsplash.com/photo-1515543904379-3d757e?w=700"),
    ("Moong Dal", "Dals & Pulses", 115, "1 kg", "Split yellow moong dal.", "https://images.unsplash.com/photo-1515543904379-3d757e?w=700"),
    ("Chana Dal", "Dals & Pulses", 95, "1 kg", "Clean chana dal.", "https://images.unsplash.com/photo-1515543904379-3d757e?w=700"),

    ("Sunflower Oil", "Oils & Ghee", 145, "1 litre", "Light everyday cooking oil.", "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=700"),
    ("Groundnut Oil", "Oils & Ghee", 190, "1 litre", "Groundnut cooking oil.", "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=700"),
    ("Coconut Oil", "Oils & Ghee", 175, "1 litre", "Pure coconut oil.", "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=700"),
    ("Ghee", "Oils & Ghee", 285, "500 ml", "Rich aromatic ghee.", "https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d?w=700"),

    ("Parle-G Biscuits", "Snacks & Biscuits", 10, "1 pack", "Classic tea-time biscuits.", "https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=700"),
    ("Good Day Cookies", "Snacks & Biscuits", 30, "1 pack", "Crunchy cookies for snack time.", "https://images.unsplash.com/photo-1499636136210-6f4ee915583e?w=700"),
    ("Potato Chips", "Snacks & Biscuits", 20, "1 pack", "Crispy salted potato chips.", "https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=700"),
    ("Mixture", "Snacks & Biscuits", 55, "200 g", "Traditional South Indian mixture.", "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=700"),

    ("Tea Powder", "Beverages", 145, "250 g", "Strong everyday tea powder.", "https://images.unsplash.com/photo-1544787219-7f47f3f8c?w=700"),
    ("Coffee Powder", "Beverages", 180, "200 g", "Aromatic filter coffee powder.", "https://images.unsplash.com/photo-1559056199-641a0ac8b55e?w=700"),
    ("Orange Juice", "Beverages", 90, "1 litre", "Refreshing orange drink.", "https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=700"),

    ("Milk Bread", "Bakery", 40, "1 loaf", "Soft sliced bread.", "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=700"),
    ("Burger Buns", "Bakery", 35, "4 pieces", "Soft bakery buns.", "https://images.unsplash.com/photo-1555507036-ab1f4038808a?w=700"),
    ("Rusk", "Bakery", 45, "200 g", "Crunchy tea-time rusk.", "https://images.unsplash.com/photo-1590080877777-1c6b7a1a7a5f?w=700"),

    ("Bath Soap", "Personal Care", 38, "1 bar", "Daily-use bathing soap.", "https://images.unsplash.com/photo-1600857544200-b2f666a9a2ec?w=700"),
    ("Shampoo", "Personal Care", 120, "180 ml", "Everyday hair cleansing shampoo.", "https://images.unsplash.com/photo-1608248543803-ba4f8c70ae0b?w=700"),
    ("Toothpaste", "Personal Care", 95, "150 g", "Fresh mint toothpaste.", "https://images.unsplash.com/photo-1609840114035-3c981b782dfe?w=700"),

    ("Detergent Powder", "Household Essentials", 110, "1 kg", "Laundry detergent powder.", "https://images.unsplash.com/photo-1585421514738-01798e348b17?w=700"),
    ("Dishwash Liquid", "Household Essentials", 85, "500 ml", "Dishwashing liquid.", "https://images.unsplash.com/photo-1585421514738-01798e348b17?w=700"),
    ("Floor Cleaner", "Household Essentials", 95, "1 litre", "Fresh floor-cleaning liquid.", "https://images.unsplash.com/photo-1585421514738-01798e348b17?w=700"),

    ("Frozen Green Peas", "Frozen Foods", 90, "500 g", "Convenient frozen green peas.", "https://images.unsplash.com/photo-1587735243615-c03f25aaff15?w=700"),
    ("Frozen Sweet Corn", "Frozen Foods", 85, "500 g", "Sweet corn kernels.", "https://images.unsplash.com/photo-1551754655-cd27e38d2076?w=700"),
]

PRODUCTS = []
for index, row in enumerate(PRODUCTS_RAW, start=1):
    name, category, price, unit, description, image = row
    PRODUCTS.append({
        "id": index, "name": name, "category": category, "price": price,
        "unit": unit, "description": description, "image": image, "stock": 25
    })

CATEGORIES = list(dict.fromkeys(p["category"] for p in PRODUCTS))
DELIVERY_CHARGE = 35
FREE_DELIVERY_LIMIT = 499


def get_product(product_id):
    return next((p for p in PRODUCTS if p["id"] == product_id), None)


def cart_details():
    cart = session.get("cart", {})
    items = []
    subtotal = 0
    for product_id, quantity in cart.items():
        product = get_product(int(product_id))
        if product and quantity > 0:
            line_total = product["price"] * quantity
            subtotal += line_total
            items.append({"product": product, "quantity": quantity, "line_total": line_total})
    delivery = 0 if subtotal == 0 or subtotal >= FREE_DELIVERY_LIMIT else DELIVERY_CHARGE
    discount = 0
    total = subtotal + delivery - discount
    return items, subtotal, delivery, discount, total


@app.context_processor
def shared_values():
    cart = session.get("cart", {})
    return {"categories": CATEGORIES, "cart_count": sum(cart.values())}


@app.route("/")
def home():
    featured = PRODUCTS[:8]
    return render_template("home.html", featured=featured, categories=CATEGORIES)


@app.route("/products")
def products():
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    sort = request.args.get("sort", "").strip()
    results = PRODUCTS[:]
    if query:
        q = query.casefold()
        results = [p for p in results if q in p["name"].casefold() or q in p["category"].casefold()]
    if category and category in CATEGORIES:
        results = [p for p in results if p["category"] == category]
    if sort == "low":
        results.sort(key=lambda p: p["price"])
    elif sort == "high":
        results.sort(key=lambda p: p["price"], reverse=True)
    return render_template("products.html", products=results, query=query, selected_category=category, sort=sort)


@app.route("/category/<path:category_name>")
def category_page(category_name):
    if category_name not in CATEGORIES:
        flash("That grocery category was not found.", "error")
        return redirect(url_for("products"))
    items = [p for p in PRODUCTS if p["category"] == category_name]
    return render_template("category.html", category_name=category_name, products=items)


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = get_product(product_id)
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("products"))
    return render_template("product_detail.html", product=product)


@app.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = get_product(product_id)
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("products"))
    try:
        quantity = int(request.form.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1
    if quantity < 1 or quantity > product["stock"]:
        flash("Please choose a valid quantity.", "error")
        return redirect(url_for("product_detail", product_id=product_id))
    cart = session.get("cart", {})
    key = str(product_id)
    new_quantity = int(cart.get(key, 0)) + quantity
    if new_quantity > product["stock"]:
        flash("Requested quantity is not available in stock.", "error")
        return redirect(url_for("cart"))
    cart[key] = new_quantity
    session["cart"] = cart
    session.modified = True
    flash(product["name"] + " added to your basket.", "success")
    return redirect(url_for("cart"))


@app.route("/cart")
def cart():
    items, subtotal, delivery, discount, total = cart_details()
    return render_template("cart.html", items=items, subtotal=subtotal,
                           delivery=delivery, discount=discount, total=total)


@app.route("/update-cart/<int:product_id>", methods=["POST"])
def update_cart(product_id):
    product = get_product(product_id)
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("cart"))
    try:
        quantity = int(request.form.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 0
    cart = session.get("cart", {})
    if quantity <= 0:
        cart.pop(str(product_id), None)
        flash("Item removed from your basket.", "success")
    elif quantity > product["stock"]:
        flash("Only " + str(product["stock"]) + " units are available.", "error")
    else:
        cart[str(product_id)] = quantity
        flash("Basket updated.", "success")
    session["cart"] = cart
    session.modified = True
    return redirect(url_for("cart"))


@app.route("/remove-from-cart/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart = session.get("cart", {})
    cart.pop(str(product_id), None)
    session["cart"] = cart
    session.modified = True
    flash("Item removed from your basket.", "success")
    return redirect(url_for("cart"))


@app.route("/checkout")
def checkout():
    items, subtotal, delivery, discount, total = cart_details()
    if not items:
        flash("Your basket is empty. Add products before checkout.", "error")
        return redirect(url_for("products"))
    return render_template("checkout.html", items=items, subtotal=subtotal,
                           delivery=delivery, discount=discount, total=total)


@app.route("/place-order", methods=["POST"])
def place_order():
    items, subtotal, delivery, discount, total = cart_details()
    if not items:
        flash("Your basket is empty.", "error")
        return redirect(url_for("products"))

    name = request.form.get("name", "").strip()
    mobile = request.form.get("mobile", "").strip()
    address = request.form.get("address", "").strip()
    city = request.form.get("city", "").strip()
    state = request.form.get("state", "").strip()
    pincode = request.form.get("pincode", "").strip()
    payment = request.form.get("payment", "Cash on Delivery")

    errors = []
    if len(name) < 2: errors.append("Enter your full name.")
    if not (mobile.isdigit() and len(mobile) == 10): errors.append("Enter a valid 10-digit mobile number.")
    if len(address) < 8: errors.append("Enter your complete delivery address.")
    if not city: errors.append("Enter your city.")
    if not state: errors.append("Enter your state.")
    if not (pincode.isdigit() and len(pincode) == 6): errors.append("Enter a valid 6-digit PIN code.")
    if payment != "Cash on Delivery": errors.append("For this demo, only Cash on Delivery is enabled.")

    if errors:
        for error in errors:
            flash(error, "error")
        return redirect(url_for("checkout"))

    order = {
        "order_id": "GR" + uuid4().hex[:8].upper(),
        "items": items,
        "subtotal": subtotal,
        "delivery": delivery,
        "discount": discount,
        "total": total,
        "name": name, "mobile": mobile, "address": address,
        "city": city, "state": state, "pincode": pincode,
        "payment": payment
    }
    session["last_order"] = order
    session["cart"] = {}
    session.modified = True
    return redirect(url_for("order_success"))


@app.route("/order-success")
def order_success():
    order = session.get("last_order")
    if not order:
        flash("No recent order was found.", "error")
        return redirect(url_for("home"))
    return render_template("order_success.html", order=order)


if __name__ == "__main__":
    app.run(debug=True)
