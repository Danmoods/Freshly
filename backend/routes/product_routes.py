from flask import Blueprint, jsonify, request
from models import db, Product
from decimal import Decimal, InvalidOperation
from routes.auth_routes import require_admin

product_bp = Blueprint("products", __name__)

@product_bp.route("/", methods=["GET"])
def get_products():

    products = Product.query.all()

    return jsonify([
        product.to_dict() for product in products
    ]), 200

@product_bp.route("/", methods=["POST"])
@require_admin
def create_product():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Product details are required"
        }), 400

    required_fields = ["name", "category", "price"]

    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({
                "error": f"{field} is required"
            }), 400

    for field in ["name", "category"]:
        if not isinstance(data[field], str) or not data[field].strip():
            return jsonify({
                "error": f"{field} must not be empty"
            }), 400

    try:
        price = Decimal(str(data["price"]))

        if not price.is_finite() or price <= 0:
            raise ValueError

    except (InvalidOperation, ValueError):
        return jsonify({
            "error": "Price must be a positive number"
        }), 400

    product = Product(
        name=data["name"].strip(),
        description=data.get("description"),
        category=data["category"].strip(),
        price=price,
        size=data.get("size"),
        image_url=data.get("image_url")
    )

    db.session.add(product)

    db.session.commit()

    return jsonify({
        "message": "Product created successfully",
        "product": product.to_dict()
    }), 201

@product_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):

    product = db.session.get(Product, product_id)

    if product is None:
        return jsonify({
            "error": "Product not found"
        }), 404

    return jsonify(product.to_dict()), 200


@product_bp.route("/<int:product_id>", methods=["PATCH"])
@require_admin
def update_product(product_id):

    product = db.session.get(Product, product_id)

    if product is None:
        return jsonify({
            "error": "Product not found"
        }), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "error": "Update details are required"
        }), 400

    allowed_fields = {
        "name", "description", "category",
        "price", "size", "image_url", "is_available"
    }

    for field in data:
        if field not in allowed_fields:
            return jsonify({
                "error": f"Cannot update {field}"
            }), 400

    for field in ["name", "category"]:
        if field in data:
            if not isinstance(data[field], str) or not data[field].strip():
                return jsonify({
                    "error": f"{field} must not be empty"
                }), 400

            data[field] = data[field].strip()

    for field in ["description", "size", "image_url"]:
        if field in data:
            if data[field] is not None and not isinstance(data[field], str):
                return jsonify({
                    "error": f"{field} must be text"
                }), 400

    if "price" in data:
        try:
            price = Decimal(str(data["price"]))

            if not price.is_finite() or price <= 0:
                raise ValueError

            data["price"] = price

        except (InvalidOperation, ValueError):
            return jsonify({
                "error": "Price must be a positive number"
            }), 400

    if "is_available" in data:
        if not isinstance(data["is_available"], bool):
            return jsonify({
                "error": "Availability must be true or false"
            }), 400

    for field, value in data.items():
        setattr(product, field, value)

    db.session.commit()

    return jsonify({
        "message": "Product updated successfully",
        "product": product.to_dict()
    }), 200


@product_bp.route("/<int:product_id>", methods=["DELETE"])
@require_admin
def delete_product(product_id):

    product = db.session.get(Product, product_id)

    if product is None:
        return jsonify({
            "error": "Product not found"
        }), 404

    product.is_available = False

    db.session.commit()

    return jsonify({
        "message": "Product archived successfully"
    }), 200