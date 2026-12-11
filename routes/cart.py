from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
import re
from models import db
from models.product import Product
from models.order import Order, OrderItem
from routes import login_required

cart_bp = Blueprint("cart", __name__)


def get_cart_products():
    cart_ids = session.get("cart", [])
    if not cart_ids:
        return [], 0.0
    products = Product.query.filter(Product.id.in_(cart_ids)).all()
    valid_products = [p for p in products if p.is_available]
    valid_ids = [p.id for p in valid_products]
    if len(valid_ids) != len(cart_ids):
        session["cart"] = valid_ids
    total = sum(p.price for p in valid_products)
    return valid_products, total


@cart_bp.route("/cart")
def view_cart():
    items, total = get_cart_products()
    return render_template("cart.html", items=items, total=total)


@cart_bp.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    if not product.is_available:
        flash("This listing is no longer available.", "danger")
        if request.form.get('buy_now') == '1':
            return redirect(url_for('cart.checkout'))
        return redirect(request.referrer or url_for("products.list_products"))

    cart = session.get("cart", [])
    if product.id in cart:
        flash("This listing is already in your cart.", "warning")
    else:
        cart.append(product.id)
        session["cart"] = cart
        flash(f"{product.username} added to your cart.", "success")

    return redirect(request.referrer or url_for("cart.view_cart"))


@cart_bp.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart = session.get("cart", [])
    if product_id in cart:
        cart.remove(product_id)
        session["cart"] = cart
        flash("Item removed from cart.", "info")
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    items, total = get_cart_products()
    if not items:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("products.list_products"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        contact_email = request.form.get("contact_email", "").strip()
        payment_method = request.form.get("payment_method", "Escrow")
        terms_accepted = request.form.get("terms_accepted")

        if not full_name or not contact_email:
            flash("Please fill in your full name and contact email.", "danger")
            return render_template("checkout.html", items=items, total=total)
        if not terms_accepted:
            flash("You must acknowledge the checkout and platform compliance terms.", "danger")
            return render_template("checkout.html", items=items, total=total)

        fresh_items = Product.query.filter(Product.id.in_([i.id for i in items])).all()
        unavailable = [p.username for p in fresh_items if not p.is_available]
        if unavailable:
            flash(f"Unavailable listing(s) removed: {', '.join(unavailable)}", "danger")
            return redirect(url_for("cart.view_cart"))

        order = Order(
            user_id=session["user_id"],
            full_name=full_name,
            contact_email=contact_email,
            payment_method=payment_method,
            total_price=sum(p.price for p in fresh_items),
            status="Pending",
        )
        db.session.add(order)
        db.session.flush()

        for product in fresh_items:
            db.session.add(OrderItem(order_id=order.id, product_id=product.id, price=product.price))

        db.session.commit()
        session["cart"] = []
        flash("Order confirmed successfully.", "success")
        return redirect(url_for("cart.order_confirmation", order_id=order.id))

    return render_template("checkout.html", items=items, total=total)


@cart_bp.route("/order/confirmation/<int:order_id>")
@login_required
def order_confirmation(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != session["user_id"]:
        flash("Unauthorized access to order.", "danger")
        return redirect(url_for("main.index"))
    return render_template("order_confirmation.html", order=order)
@cart_bp.route("/api/sepay-webhook", methods=["POST"])
def sepay_webhook():
    auth_header = request.headers.get("Authorization", "")
    if auth_header != "Apikey KHO_TIKTOK_SECRET_2026":
        return jsonify({"success": False, "message": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    content = data.get("content", "")
    transfer_amount = float(data.get("transferAmount", 0))
    transfer_type = data.get("transferType", "")

    if transfer_type != "in":
        return jsonify({"success": True, "message": "Ignored"}), 200

    match = re.search(r"DH(\d+)", content, re.IGNORECASE)
    if not match:
        return jsonify({"success": False, "message": "Order ID not found"}), 200

    order_id = int(match.group(1))
    order = Order.query.get(order_id)

    if order and transfer_amount >= order.total_price:
            order.status = "Completed"
            for item in order.items:
                if item.product:
                    item.product.is_available = False
    db.session.commit()
    if request.form.get('buy_now') == '1':
        return redirect(url_for('cart.checkout'))
    return jsonify({"success": True, "message": f"Order #{order_id} paid"}), 200

    return jsonify({"success": False, "message": "Order not found or insufficient amount"}), 200