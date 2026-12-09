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


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)