from datetime import datetime, timedelta
from flask import Flask, session
from werkzeug.security import generate_password_hash
from config import Config
from models import db
from models.user import User
from models.product import Product
from models.order import Order, OrderItem, Favorite


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    from routes.main import main_bp
    from routes.auth import auth_bp
    from routes.products import products_bp
    from routes.cart import cart_bp
    from routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(admin_bp)

    @app.context_processor
    def inject_globals():
        cart = session.get("cart", [])
        current_user = None
        favorite_ids = set()
        if session.get("user_id"):
            current_user = db.session.get(User, session["user_id"])
            if current_user:
                favorite_ids = {f.product_id for f in current_user.favorites}
        return {
            "current_user": current_user,
            "cart_count": len(cart),
            "favorite_ids": favorite_ids,
        }

    with app.app_context():
        db.create_all()
        seed_demo_data()

    return app


def seed_demo_data():
    """Tạo dữ liệu mẫu minh họa khi chạy lần đầu."""
    if User.query.first() is None:
        admin = User(
            username="admin_root",
            email="admin@tiktokmarket.demo",
            password_hash=generate_password_hash("Admin@12345"),
            role="admin",
        )
        demo_user = User(
            username="minh_creator",
            email="demo@tiktokmarket.demo",
            password_hash=generate_password_hash("Demo@12345"),
            role="user",
        )
        db.session.add_all([admin, demo_user])
        db.session.commit()

    if Product.query.first() is None:
        demo_products = [
            Product(
                username="@neon.beats.demo",
                profile_image="https://api.dicebear.com/7.x/shapes/svg?seed=neonbeats",
                followers=485000,
                likes=12400000,
                category="Âm nhạc & Nhảy",
                description="Tài khoản mẫu minh họa chủ đề nhạc remix, EDM và clip vũ đạo với chỉ số tương tác cao.",
                price=2450000,
                status="Demo Xác thực",
                created_at=datetime.utcnow() - timedelta(days=12),
                is_available=True,
                is_featured=True,
            ),
            Product(
                username="@pixel.quest.demo",
                profile_image="https://api.dicebear.com/7.x/shapes/svg?seed=pixelquest",
                followers=312000,
                likes=8900000,
                category="Game & Esports",
                description="Tài khoản mẫu minh họa chuyên highlight game mobile, esports và mẹo leo rank.",
                price=1690000,
                status="Demo Xác thực",
                created_at=datetime.utcnow() - timedelta(days=9),
                is_available=True,
                is_featured=True,
            ),
            Product(
                username="@velvet.style.demo",
                profile_image="https://api.dicebear.com/7.x/shapes/svg?seed=velvetstyle",
                followers=620000,
                likes=19800000,
                category="Thời trang & Làm đẹp",
                description="Tài khoản mẫu minh họa định hướng phối đồ streetwear, review mỹ phẩm và lookbook.",
                price=3400000,
                status="Demo Xác thực",
                created_at=datetime.utcnow() - timedelta(days=7),
                is_available=True,
                is_featured=True,
            ),
            Product(
                username="@byte.future.demo",
                profile_image="https://api.dicebear.com/7.x/shapes/svg?seed=bytefuture",
                followers=198000,
                likes=4300000,
                category="Công nghệ & AI",
                description="Tài khoản mẫu minh họa chuyên review đồ công nghệ, góc setup và công cụ AI.",
                price=1250000,
                status="Demo Xác thực",
                created_at=datetime.utcnow() - timedelta(days=5),
                is_available=True,
                is_featured=True,
            ),
            Product(
                username="@chef.midnight.demo",
                profile_image="https://api.dicebear.com/7.x/shapes/svg?seed=chefmidnight",
                followers=275000,
                likes=7600000,
                category="Ẩm thực & Đời sống",
                description="Tài khoản mẫu minh họa chuyên công thức nấu ăn nhanh 30 giây và review quán ăn.",
                price=1480000,
                status="Demo Tiêu chuẩn",
                created_at=datetime.utcnow() - timedelta(days=4),
                is_available=True,
                is_featured=False,
            ),
            Product(
                username="@iron.pulse.demo",
                profile_image="https://api.dicebear.com/7.x/shapes/svg?seed=ironpulse",
                followers=142000,
                likes=3100000,
                category="Thể hình & Sức khỏe",
                description="Tài khoản mẫu minh họa chia sẻ lịch tập gym, dinh dưỡng và nhật ký thay đổi vóc dáng.",
                price=890000,
                status="Demo Tiêu chuẩn",
                created_at=datetime.utcnow() - timedelta(days=3),
                is_available=True,
                is_featured=False,
            ),
            Product(
                username="@laugh.loop.demo",
                profile_image="https://api.dicebear.com/7.x/shapes/svg?seed=laughloop",
                followers=890000,
                likes=31500000,
                category="Hài hước & Giải trí",
                description="Tài khoản mẫu minh họa chuyên tiểu phẩm hài ngắn và tình huống đời thường dễ viral.",
                price=4200000,
                status="Demo Xác thực",
                created_at=datetime.utcnow() - timedelta(days=2),
                is_available=True,
                is_featured=False,
            ),
            Product(
                username="@nomad.frames.demo",
                profile_image="https://api.dicebear.com/7.x/shapes/svg?seed=nomadframes",
                followers=215000,
                likes=5400000,
                category="Du lịch & Khám phá",
                description="Tài khoản mẫu minh họa chuyên cảnh quay du lịch điện ảnh, review homestay và địa điểm check-in.",
                price=1350000,
                status="Demo Tiêu chuẩn",
                created_at=datetime.utcnow() - timedelta(days=1),
                is_available=True,
                is_featured=False,
            ),
        ]
        db.session.add_all(demo_products)
        db.session.commit()


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)