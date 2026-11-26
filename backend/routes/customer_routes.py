from flask import Blueprint, jsonify, request
from models import db, Customer
from sqlalchemy.exc import IntegrityError
import re

customer_bp = Blueprint("customers", __name__)

def normalize_phone(phone):

    if not isinstance(phone, str):
        return None

    phone = re.sub(r"[\s-]", "", phone)

    if phone.startswith("0"):
        phone = "+254" + phone[1:]

    elif phone.startswith("254"):
        phone = "+" + phone

    if not re.fullmatch(r"\+254[17][0-9]{8}", phone):
        return None

    return phone


@customer_bp.route("/register", methods=["POST"])
def register_customer():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Registration details are required"
        }), 400

    full_name = data.get("full_name")
    phone_number = normalize_phone(data.get("phone_number"))
    password = data.get("password")

    # Validate full name
    if (
        not isinstance(full_name, str)
        or not full_name.strip()
        or len(full_name.strip()) > 100
    ):
        return jsonify({
            "error": "Enter a valid full name"
        }), 400

    # Validate phone number
    if phone_number is None:
        return jsonify({
            "error": "Enter a valid Kenyan phone number"
        }), 400

    # Validate password
    if (
        not isinstance(password, str)
        or len(password) < 8
        or len(password) > 128
    ):
        return jsonify({
            "error": "Password must contain 8 to 128 characters"
        }), 400

    # Check whether customer exists
    existing_customer = Customer.query.filter_by(
        phone_number=phone_number
    ).first()

    if existing_customer:
        return jsonify({
            "error": "Phone number is already registered"
        }), 409

    # Create customer
    customer = Customer(
        full_name=full_name.strip(),
        phone_number=phone_number
    )

    # Hash password
    customer.set_password(password)

    # Save customer
    db.session.add(customer)

    try:
        db.session.commit()

    except IntegrityError:
        db.session.rollback()

        return jsonify({
            "error": "Registration conflicts with an existing account"
        }), 409

    return jsonify({
        "message": "Customer registered successfully",
        "customer": customer.to_dict()
    }), 201