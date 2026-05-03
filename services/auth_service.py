# services/auth_service.py
import jwt
from datetime import datetime, timedelta, timezone
from config import JWT_SECRET, VALID_USERS
from flask import request, jsonify
from functools import wraps
from werkzeug.security import check_password_hash

JWT_ALGORITHM = "HS256"


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401
        token = auth_header.split(" ")[1]
        try:
            jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
        return f(*args, **kwargs)
    return decorated


def create_token(username):
    payload = {
        "user": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=2),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def validate_user(username, password):
    stored_hash = VALID_USERS.get(username)
    return stored_hash and check_password_hash(stored_hash, password)
