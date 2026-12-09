from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from models import db
from models.product import Product
from models.order import Favorite
from routes import login_required

products_bp = Blueprint("products", __name__)


@products_bp.route("/products")
def list_products():
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    min_followers = request.args.get("min_followers", type=int)
    max_price = request.args.get("max_price", type=float)
    sort = request.args.get("sort", "newest")

    query = Product.query

    if search:
        query = query.filter(Product.username.ilike(f"%{search}%"))
    if category:
        query = query.filter(Product.category == category)
    if min_followers:
        query = query.filter(Product.followers >= min_followers)
    if max_price:
        query = query.filter(Product.price <= max_price)

    if sort == "price_asc":
        query = query.order_by(Product.price.asc())
    elif sort == "price_desc":
        query = query.order_by(Product.price.desc())
    else:
        query = query.order_by(Product.created_at.desc())

    products = query.all()
    categories = [c[0] for c in db.session.query(Product.category).distinct().all()]

    return render_template(
        "products.html",
        products=products,
        categories=categories,
        search=search,
        selected_category=category,
        min_followers=min_followers or "",
        max_price=max_price or "",
        sort=sort,
    )


@products_bp.route("/products/<int:product_id>")
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    related = (
        Product.query.filter(
            Product.category == product.category,
            Product.id != product.id,
            Product.is_available.is_(True),
        )
        .limit(3)
        .all()
    )
    return render_template("product_detail.html", product=product, related=related)


@products_bp.route("/favorites/toggle/<int:product_id>", methods=["POST"])
@login_required
def toggle_favorite(product_id):
    product = Product.query.get_or_404(product_id)
    user_id = session["user_id"]
    existing = Favorite.query.filter_by(user_id=user_id, product_id=product.id).first()

    if existing:
        db.session.delete(existing)
        db.session.commit()
        favorited = False
    else:
        db.session.add(Favorite(user_id=user_id, product_id=product.id))
        db.session.commit()
        favorited = True

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"favorited": favorited, "product_id": product.id})

    flash("Added to favorites." if favorited else "Removed from favorites.", "info")
    return redirect(request.referrer or url_for("products.list_products"))