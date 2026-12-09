from datetime import datetime
from models import db


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    profile_image = db.Column(db.String(300), nullable=False)
    followers = db.Column(db.Integer, nullable=False, default=0)
    likes = db.Column(db.Integer, nullable=False, default=0)
    category = db.Column(db.String(60), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(40), default="Demo Standard", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_available = db.Column(db.Boolean, default=True, nullable=False)
    is_featured = db.Column(db.Boolean, default=False, nullable=False)
    gallery_images = db.Column(db.Text, default="")

    order_items = db.relationship("OrderItem", backref="product", lazy=True)
    favorites = db.relationship("Favorite", backref="product", lazy=True, cascade="all, delete-orphan")

    def formatted_followers(self):
        if self.followers >= 1_000_000:
            return f"{self.followers / 1_000_000:.1f}M"
        if self.followers >= 1_000:
            return f"{self.followers / 1_000:.1f}K"
        return str(self.followers)

    def formatted_likes(self):
        if self.likes >= 1_000_000:
            return f"{self.likes / 1_000_000:.1f}M"
        if self.likes >= 1_000:
            return f"{self.likes / 1_000:.1f}K"
        return str(self.likes)

    def gallery_list(self):
        if not self.gallery_images:
            return []
        return [url.strip() for url in self.gallery_images.splitlines() if url.strip()]