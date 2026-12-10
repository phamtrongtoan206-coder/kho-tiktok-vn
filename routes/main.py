from flask import Blueprint, render_template
from models.product import Product
from models.user import User
from models.order import Order

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    featured_products = (
        Product.query.filter_by(is_featured=True, is_available=True)
        .order_by(Product.created_at.desc())
        .limit(4)
        .all()
    )
    recent_products = (
        Product.query.filter_by(is_available=True)
        .order_by(Product.created_at.desc())
        .limit(4)
        .all()
    )
    categories = [
        {"name": "Âm nhạc & Nhảy", "icon": "fa-music"},
        {"name": "Game & Esports", "icon": "fa-gamepad"},
        {"name": "Thời trang & Làm đẹp", "icon": "fa-gem"},
        {"name": "Công nghệ & AI", "icon": "fa-microchip"},
        {"name": "Ẩm thực & Đời sống", "icon": "fa-utensils"},
        {"name": "Hài hước & Giải trí", "icon": "fa-face-laugh-beam"},
    ]
    stats = {
        "total_listings": Product.query.count(),
        "total_users": User.query.count(),
        "completed_orders": Order.query.count(),
    }
    reviews = [
        {
            "name": "Minh Anh",
            "role": "Chủ shop thời trang",
            "text": "Giao diện dễ nhìn, lọc nhanh theo số lượng follower và chủ đề. Trải nghiệm đặt hàng rất mượt.",
            "rating": 5,
        },
        {
            "name": "Hoàng Nam",
            "role": "Chuyên viên Marketing",
            "text": "Thông số kênh hiển thị rõ ràng, tìm kiếm nhanh trên cả máy tính lẫn điện thoại.",
            "rating": 5,
        },
        {
            "name": "Thu Trang",
            "role": "Nhà sáng tạo nội dung",
            "text": "Thích tính năng lưu danh sách yêu thích để so sánh các kênh trước khi quyết định.",
            "rating": 5,
        },
    ]
    return render_template(
        "index.html",
        featured_products=featured_products,
        recent_products=recent_products,
        categories=categories,
        stats=stats,
        reviews=reviews,
    )
@main_bp.route("/contact")
def contact():
    return render_template("contact.html")