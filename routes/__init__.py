from functools import wraps
from flask import session, redirect, url_for, flash
from models import db
from models.user import User


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please sign in to access this page.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        user_id = session.get("user_id")
        if not user_id:
            flash("Administrator login required.", "danger")
            return redirect(url_for("auth.login"))
        user = db.session.get(User, user_id)
        if not user or not user.is_admin:
            flash("Access denied. Administrator privileges required.", "danger")
            return redirect(url_for("main.index"))
        return f(*args, **kwargs)
    return decorated