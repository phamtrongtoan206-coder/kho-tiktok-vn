import os
import uuid
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import func
from models import db
from models.user import User
from models.product import Product
from models.order import Order
from routes import admin_required
import cloudinary
import cloudinary.uploader

cloudinary.config(
    cloud_name=os.environ.get("CLOUDINARY_CLOUD_NAME"),
    api_key=os.environ.get("CLOUDINARY_API_KEY"),
    api_secret=os.environ.get("CLOUDINARY_API_SECRET"),
    secure=True
)
admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@admin_required
def dashboard():
    total_products = Product.query.count()
    total_orders = Order.query.count()
    total_users = User.query.count()
    total_revenue = db.session.query(func.coalesce(func.sum(Order.total_price), 0.0)).scalar()

    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    customers = User.query.order_by(User.created_at.desc()).all()

    return render_template(
        "admin/dashboard.html",
        total_products=total_products,
        total_orders=total_orders,
        total_users=total_users,
        total_revenue=total_revenue,
        recent_orders=recent_orders,
        customers=customers,
    )


@admin_bp.route("/products")
@admin_required
def manage_products():
    products = Product.query.order_by(Product.created_at.desc()).all()
    return render_template("admin/products.html", products=products)


@admin_bp.route("/products/add", methods=["POST"])
@admin_required
def add_product():
    try:
        username = request.form.get("username", "").strip()
        upload_folder = os.path.join('static', 'uploads')
        os.makedirs(upload_folder, exist_ok=True)

        # 1. Lưu ảnh đại diện
        profile_image_url = ""
        profile_file = request.files.get('profile_image_file')
        if profile_file and profile_file.filename:
            upload_result = cloudinary.uploader.upload(profile_file)
            profile_image_url = upload_result["secure_url"]

        # 2. Lưu nhiều ảnh chi tiết
        gallery_urls = []
        gallery_files = request.files.getlist('gallery_files')
        for file in gallery_files:
            if file and file.filename:
                upload_result = cloudinary.uploader.upload(file)
                gallery_urls.append(upload_result["secure_url"])

        gallery_images_str = "\n".join(gallery_urls)
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        status = request.form.get("status", "Standard").strip()
        ownership_verified = request.form.get("ownership_verified")

        try:
            followers = int(request.form.get("followers", 0))
            likes = int(request.form.get("likes", 0))
            price = float(request.form.get("price", 0))
        except ValueError:
            flash("Followers, likes, and price must be valid numbers.", "danger")
            return redirect(url_for("admin.manage_products"))

        if not username or not category or not description or price <= 0:
            flash("All required fields must be valid.", "danger")
            return redirect(url_for("admin.manage_products"))

        if not ownership_verified:
            flash("You must confirm ownership/authorization verification before adding a listing.", "danger")
            return redirect(url_for("admin.manage_products"))

        if not username.startswith("@"):
            username = f"@{username}"

        if Product.query.filter_by(username=username).first():
            flash("A listing with that username already exists.", "danger")
            return redirect(url_for("admin.manage_products"))

        if not profile_image_url:
            seed = username.replace("@", "")
            profile_image_url = f"https://api.dicebear.com/7.x/shapes/svg?seed={seed}"

        product = Product(
            username=username,
            profile_image=profile_image_url,
            gallery_images=gallery_images_str,
            followers=followers,
            likes=likes,
            category=category,
            description=description,
            price=price,
            status=status,
            is_available=True,
            is_featured=bool(request.form.get("is_featured")),
        )
        db.session.add(product)
        db.session.commit()
        flash(f"Listing {username} created successfully.", "success")
        return redirect(url_for("admin.manage_products"))
    except Exception as e:
        print("LOI ADD PRODUCT:", str(e), flush=True)
        return f"Lỗi chi tiết: {str(e)}", 500

@admin_bp.route("/products/edit/<int:product_id>", methods=["POST"])
@admin_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    try:
        product.category = request.form.get("category", product.category).strip()
        product.followers = int(request.form.get("followers", product.followers))
        product.likes = int(request.form.get("likes", product.likes))
        product.price = float(request.form.get("price", product.price))
        product.status = request.form.get("status", product.status).strip()
        product.description = request.form.get("description", product.description).strip()
        product.is_available = bool(request.form.get("is_available"))
        product.is_featured = bool(request.form.get("is_featured"))
        if "gallery_images" in request.form:
            product.gallery_images = request.form.get("gallery_images", "").strip()
        db.session.commit()
        flash(f"Updated {product.username}.", "success")
    except ValueError:
        flash("Invalid numeric values provided.", "danger")
    return redirect(url_for("admin.manage_products"))


@admin_bp.route("/products/delete/<int:product_id>", methods=["POST"])
@admin_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    try:
        db.session.delete(product)
        db.session.commit()
        flash(f"Đã xóa {product.username}.", "info")
    except Exception as e:
        db.session.rollback()
        # Nếu vướng đơn hàng/giỏ hàng thì chuyển sang ẩn thay vì xóa cứng
        product.is_available = False
        db.session.commit()
        flash(f"Tài khoản {product.username} đã có đơn hàng nên được chuyển sang trạng thái Ẩn.", "warning")
    return redirect(url_for("admin.manage_products"))


@admin_bp.route("/orders/status/<int:order_id>", methods=["POST"])
@admin_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get("status", "").strip()
    if new_status in {"Completed (Demo)", "Pending Verification", "Cancelled"}:
        order.status = new_status
        db.session.commit()
        flash(f"Order #{order.id} updated to {new_status}.", "success")
    return redirect(url_for("admin.dashboard"))