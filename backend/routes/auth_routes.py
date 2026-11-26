from flask import Blueprint, jsonify, request, g
from models import db, Customer, AuthSession
from routes.customer_routes import normalize_phone

from datetime import datetime, timezone, timedelta
from functools import wraps
import secrets
import hashlib


auth_bp = Blueprint("auth", __name__)


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Login details are required"
        }), 400

    phone_number = normalize_phone(
        data.get("phone_number")
    )

    password = data.get("password")

    if (
        phone_number is None
        or not isinstance(password, str)
        or not password
        or len(password) > 128
    ):
        return jsonify({
            "error": "Phone number and password are required"
        }), 400

    customer = Customer.query.filter_by(
        phone_number=phone_number
    ).first()

    if (
        customer is None
        or not customer.is_active
        or not customer.check_password(password)
    ):
        return jsonify({
            "error": "Invalid phone number or password"
        }), 401

    # Generate authentication token
    token = secrets.token_urlsafe(32)

    # Create authentication session
    auth_session = AuthSession(
        customer_id=customer.id,
        token_hash=hash_token(token),
        expires_at=utc_now() + timedelta(hours=24)
    )

    db.session.add(auth_session)
    db.session.commit()

    return jsonify({
        "message": "Login successful",
        "token": token,
        "customer": customer.to_dict()
    }), 200


def require_customer(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        authorization = request.headers.get(
            "Authorization", ""
        )

        parts = authorization.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({
                "error": "Authentication required"
            }), 401

        token = parts[1]

        auth_session = AuthSession.query.filter_by(
            token_hash=hash_token(token)
        ).first()

        if (
            auth_session is None
            or auth_session.expires_at <= utc_now()
        ):
            return jsonify({
                "error": "Invalid or expired token"
            }), 401

        customer = auth_session.customer

        if customer is None or not customer.is_active:
            return jsonify({
                "error": "Account unavailable"
            }), 401

        g.customer = customer
        g.auth_session = auth_session

        return func(*args, **kwargs)

    return wrapper

def require_admin(func):

    @wraps(func)
    @require_customer
    def wrapper(*args, **kwargs):

        if g.customer.role != "admin":

            return jsonify({
                "error": "Administrator access required"
            }), 403

        return func(*args, **kwargs)

    return wrapper


@auth_bp.route("/me", methods=["GET"])
@require_customer
def get_current_customer():

    return jsonify({
        "customer": g.customer.to_dict()
    }), 200

@auth_bp.route("/logout", methods=["POST"])
@require_customer
def logout():

    db.session.delete(g.auth_session)

    db.session.commit()

    return jsonify({
        "message": "Logout successful"
    }), 200