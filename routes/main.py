from flask import Blueprint, render_template, request, jsonify
from google import genai
from models.product import Product
from models.user import User
from models.order import Order

main_bp = Blueprint("main", __name__)
ai_client = genai.Client()

SYSTEM_PROMPT = """
Bạn là trợ lý ảo CSKH của sàn giao dịch Kho Tiktok VN.
Nhiệm vụ: Tư vấn ngắn gọn, thân thiện, chính xác cho khách hàng bằng tiếng Việt.
Thông tin shop:
- Chuyên cung cấp kênh TikTok sạch, minh bạch chỉ số, hỗ trợ đổi thông tin chính chủ.
- Thanh toán: Chuyển khoản tự động qua mã VietQR (xác nhận trong 5-10 giây).
- Bảo hành & Hỗ trợ: Nếu cần gặp nhân viên trực tiếp, hướng dẫn khách bấm vào mục Contact trên thanh menu hoặc liên hệ Zalo/Hotline: 0847.378.555.
"""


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
@main_bp.route("/api/chat", methods=["POST"])
def ai_chat():
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()
    if not user_message:
        return jsonify({"reply": "Bạn cần hỗ trợ thông tin gì ạ?"})

    try:
        interaction = ai_client.interactions.create(
            model="gemini-4-hydrogen",
            system_instruction=SYSTEM_PROMPT,
            input=user_message,
            generation_config={
                "temperature": 0.7,
                "max_output_tokens": 500,
                "thinking_level": "low",
            },
        )
        return jsonify({"reply": interaction.output_text})
    except Exception:
        return jsonify({"reply": "Hệ thống đang bận, bạn vui lòng nhắn qua Zalo 0847.378.555 để được hỗ trợ ngay nhé!"})