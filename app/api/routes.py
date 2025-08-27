from functools import wraps
from flask import Blueprint, jsonify, request, abort
from app.database.models import Order
from app.web.app import db
from config import API_SECRET_KEY

# Create a Blueprint for the API
api_bp = Blueprint('api', __name__, url_prefix='/api')

# --- API Key Decorator ---
def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if request.headers.get('X-API-KEY') and request.headers.get('X-API-KEY') == API_SECRET_KEY:
            return f(*args, **kwargs)
        else:
            abort(401, description="Unauthorized: Invalid or missing API Key.")
    return decorated_function

# --- API Routes ---
@api_bp.route('/status', methods=['GET'])
def api_status():
    return jsonify({"status": "ok", "message": "API is running"}), 200

@api_bp.route('/orders', methods=['GET'])
@require_api_key
def get_orders():
    """
    Returns a list of all orders.
    """
    try:
        orders = db.session.query(Order).all()
        orders_list = []
        for order in orders:
            orders_list.append({
                'id': order.id,
                'user_id': order.user_id,
                'service_id': order.service_id,
                'status': order.status,
                'created_at': order.created_at.isoformat()
            })
        return jsonify(orders_list)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
