# routes/auth.py
from flask import Blueprint, request, jsonify
from services.auth_service import create_token
from config import config
from werkzeug.security import check_password_hash
from services.auth_service import require_auth
from utils.logging import get_logger

logger = get_logger(__name__)
auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/token", methods=["POST"])
def get_token():
    """
    Generate Authentication Token
    ---
    parameters:
      - name: Authorization
        in: header
        type: string
        required: true
        description: Basic Auth credentials in the format `username:password`.
    responses:
      200:
        description: Authentication token generated successfully.
        examples:
          application/json: {"token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."}
      401:
        description: Invalid or missing credentials.
    """
    auth = request.authorization
    if not auth or not auth.username or not auth.password:
        return jsonify({"error": "Missing Basic Auth credentials"}), 401

    valid_users = config.get("valid_users", {})
    stored_hash = valid_users.get(auth.username)

    if not stored_hash or not check_password_hash(stored_hash, auth.password):
        logger.warning(f"Authentication failed for user: {auth.username}")
        return jsonify({"error": "Invalid username or password"}), 401

    # ✅ Use shared token generator
    token = create_token(auth.username)
    logger.info(f"Token generated successfully for user: {auth.username}")
    return jsonify({"token": token})


@auth_bp.route("/clear-cache", methods=["POST"])
@require_auth
def clear_cache():
    """
    Clear Cache
    ---
    responses:
      200:
        description: Cache cleared successfully.
      500:
        description: Failed to clear cache.
    """
    try:
        # ✅ Use shared cache clearing function
        config["cache"].clear()
        logger.debug("Cache cleared successfully")
        return jsonify({"message": "Cache cleared successfully"}), 200
    except Exception as e:
        logger.error(f"Error clearing cache: {str(e)}")
        return jsonify({"error": str(e)}), 500
