from flask import Blueprint, jsonify, request, g

from models import db, Product, Order, OrderItem

from routes.auth_routes import require_customer

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo
from decimal import Decimal


order_bp = Blueprint("orders", __name__)

def validate_booking(data):

    # Convert strings into Python date and time objects
    try:

        event_date = date.fromisoformat(
            data.get("event_date")
        )

        event_time = time.fromisoformat(
            data.get("event_time")
        )

        delivery_date = date.fromisoformat(
            data.get("delivery_date")
        )

        delivery_time = time.fromisoformat(
            data.get("delivery_time")
        )

        # Enforce consistent input formats
        if (
            event_date.isoformat() != data.get("event_date")
            or delivery_date.isoformat() != data.get("delivery_date")
            or event_time.strftime("%H:%M") != data.get("event_time")
            or delivery_time.strftime("%H:%M") != data.get("delivery_time")
        ):
            raise ValueError

    except (ValueError, TypeError):

        return None, (
            "Enter valid dates (YYYY-MM-DD) "
            "and times (HH:MM)"
        )

    # Get today's date in Kenya
    today = datetime.now(
        ZoneInfo("Africa/Nairobi")
    ).date()

    minimum_date = today + timedelta(days=2)

    # Check advance booking
    if delivery_date < minimum_date:

        return None, (
            "Orders must be placed at least "
            "two days before delivery"
        )

    # Combine dates and times
    event_datetime = datetime.combine(
        event_date,
        event_time
    )

    delivery_datetime = datetime.combine(
        delivery_date,
        delivery_time
    )

    # Ensure delivery occurs before or at the event start
    if delivery_datetime > event_datetime:

        return None, (
            "Delivery cannot occur after the event starts"
        )

    return {
        "event_date": event_date,
        "event_time": event_time,
        "delivery_date": delivery_date,
        "delivery_time": delivery_time
    }, None

@order_bp.route("/", methods=["POST"])
@require_customer
def create_order():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Order details are required"
        }), 400

    items = data.get("items")
    delivery_address = data.get("delivery_address")

    # Validate order items
    if not isinstance(items, list) or not items:
        return jsonify({
            "error": "Your cart is empty"
        }), 400

    if len(items) > 20:
        return jsonify({
            "error": "Too many products in one order"
        }), 400

    # Validate delivery address
    if (
        not isinstance(delivery_address, str)
        or not delivery_address.strip()
        or len(delivery_address.strip()) > 250
    ):
        return jsonify({
            "error": "Enter a valid delivery address"
        }), 400

    
    # Validate booking schedule
    booking, error = validate_booking(data)

    if error:
        return jsonify({
            "error": error
        }), 400


    # Validate special instructions
    special_instructions = data.get(
        "special_instructions"
    )

    if special_instructions is not None:

        if (
            not isinstance(special_instructions, str)
            or len(special_instructions) > 500
        ):
            return jsonify({
                "error": "Special instructions must not exceed 500 characters"
            }), 400

        special_instructions = (
            special_instructions.strip() or None
        )

    total_amount = Decimal("0.00")

    # Create order
    order = Order(

        customer_id=g.customer.id,

        event_date=booking["event_date"],

        event_time=booking["event_time"],

        delivery_date=booking["delivery_date"],

        delivery_time=booking["delivery_time"],

        delivery_address=delivery_address.strip(),

        special_instructions=special_instructions,

        total_amount=total_amount,

        status="pending"
    )

    seen_products = set()

    # Process each product
    for item in items:

        if not isinstance(item, dict):
            return jsonify({
                "error": "Invalid order item"
            }), 400

        product_id = item.get("product_id")
        quantity = item.get("quantity")

        if type(product_id) is not int or product_id <= 0:
            return jsonify({
                "error": "Invalid product ID"
            }), 400

        if type(quantity) is not int or not 1 <= quantity <= 100:
            return jsonify({
                "error": "Quantity must be between 1 and 100"
            }), 400

        if product_id in seen_products:
            return jsonify({
                "error": "Duplicate product in order"
            }), 400

        seen_products.add(product_id)

        product = db.session.get(Product, product_id)

        if product is None:
            return jsonify({
                "error": "Product not found"
            }), 404

        if not product.is_available:
            return jsonify({
                "error": f"{product.name} is unavailable"
            }), 400

        # Calculate subtotal
        subtotal = product.price * quantity

        # Create order item
        order_item = OrderItem(
            product_id=product.id,
            product_name=product.name,
            quantity=quantity,
            unit_price=product.price,
            subtotal=subtotal
        )

        order.items.append(order_item)

        total_amount += subtotal

    # Set final total
    order.total_amount = total_amount

    # Save order and its items
    db.session.add(order)
    db.session.commit()

    return jsonify({
        "message": "Order placed successfully",
        "order": order.to_dict()
    }), 201

@order_bp.route("/", methods=["GET"])
@require_customer
def get_customer_orders():

    orders = Order.query.filter_by(
        customer_id=g.customer.id
    ).order_by(
        Order.created_at.desc()
    ).all()

    return jsonify([
        order.to_dict() for order in orders
    ]), 200


@order_bp.route("/booking-info", methods=["GET"])
def get_booking_info():

    today = datetime.now(
        ZoneInfo("Africa/Nairobi")
    ).date()

    minimum_date = today + timedelta(days=2)

    return jsonify({

        "current_date": today.isoformat(),

        "minimum_delivery_date": minimum_date.isoformat(),

        "advance_booking_days": 2,

        "timezone": "Africa/Nairobi"

    }), 200


@order_bp.route(
    "/<int:order_id>/cancel",
    methods=["PATCH"]
)
@require_customer
def cancel_order(order_id):

    updated = Order.query.filter_by(
        id=order_id,
        customer_id=g.customer.id,
        status="pending"
    ).update({
        "status": "cancelled"
    })

    db.session.commit()

    if updated == 0:

        order = Order.query.filter_by(
            id=order_id,
            customer_id=g.customer.id
        ).first()

        if order is None:
            return jsonify({
                "error": "Order not found"
            }), 404

        return jsonify({
            "error": "Only pending orders can be cancelled"
        }), 409

    return jsonify({
        "message": "Order cancelled successfully",
        "order_id": order_id,
        "status": "cancelled"
    }), 200