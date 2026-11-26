from flask import Blueprint, jsonify, request
from models import db, Customer, Product, Order, Feedback
from routes.auth_routes import require_admin

from sqlalchemy import func
from datetime import datetime
from zoneinfo import ZoneInfo
from decimal import Decimal


admin_bp = Blueprint("admin", __name__)

VALID_TRANSITIONS = {

    "pending": [
        "confirmed",
        "rejected",
        "cancelled"
    ],

    "confirmed": [
        "preparing",
        "cancelled"
    ],

    "preparing": [
        "out_for_delivery",
        "cancelled"
    ],

    "out_for_delivery": [
        "delivered"
    ],

    "delivered": [],

    "cancelled": [],

    "rejected": []
}

@admin_bp.route("/customers", methods=["GET"])
@require_admin
def get_customers():

    customers = Customer.query.filter_by(
        role="customer"
    ).order_by(
        Customer.created_at.desc()
    ).all()

    return jsonify([
        customer.to_dict()
        for customer in customers
    ]), 200

@admin_bp.route("/orders", methods=["GET"])
@require_admin
def get_all_orders():

    status = request.args.get("status")

    query = Order.query

    if status:
        query = query.filter_by(status=status)

    orders = query.order_by(
        Order.created_at.desc()
    ).all()

    results = []

    for order in orders:

        order_data = order.to_dict()

        order_data["customer"] = (
            order.customer.to_dict()
        )

        results.append(order_data)

    return jsonify(results), 200

@admin_bp.route("/orders/<int:order_id>", methods=["GET"])
@require_admin
def get_admin_order(order_id):

    order = db.session.get(Order, order_id)

    if order is None:
        return jsonify({
            "error": "Order not found"
        }), 404

    order_data = order.to_dict()

    order_data["customer"] = (
        order.customer.to_dict()
    )

    return jsonify(order_data), 200


@admin_bp.route(
    "/orders/<int:order_id>/status",
    methods=["PATCH"]
)
@require_admin
def update_order_status(order_id):

    order = db.session.get(Order, order_id)

    if order is None:
        return jsonify({
            "error": "Order not found"
        }), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Status details are required"
        }), 400

    new_status = data.get("status")

    if (
        not isinstance(new_status, str)
        or new_status not in VALID_TRANSITIONS
    ):
        return jsonify({
            "error": "Invalid order status"
        }), 400

    current_status = order.status

    allowed_statuses = VALID_TRANSITIONS.get(
        current_status, []
    )

    if new_status not in allowed_statuses:
        return jsonify({
            "error": (
                f"Cannot change status from "
                f"{current_status} to {new_status}"
            )
        }), 409

    updated = Order.query.filter_by(
        id=order_id,
        status=current_status
    ).update({
        "status": new_status
    })

    if updated == 0:
        db.session.rollback()

        return jsonify({
            "error": "Order status has changed. Try again."
        }), 409

    db.session.commit()

    order = db.session.get(Order, order_id)

    return jsonify({
        "message": "Order status updated successfully",
        "order": order.to_dict()
    }), 200

@admin_bp.route("/deliveries", methods=["GET"])
@require_admin
def get_upcoming_deliveries():

    today = datetime.now(
        ZoneInfo("Africa/Nairobi")
    ).date()

    deliveries = Order.query.filter(

        Order.delivery_date >= today,

        Order.status.in_([
            "confirmed",
            "preparing",
            "out_for_delivery"
        ])

    ).order_by(

        Order.delivery_date.asc(),
        Order.delivery_time.asc()

    ).all()

    results = []

    for order in deliveries:

        order_data = order.to_dict()

        order_data["customer"] = (
            order.customer.to_dict()
        )

        results.append(order_data)

    return jsonify(results), 200

@admin_bp.route("/dashboard", methods=["GET"])
@require_admin
def get_dashboard():

    total_customers = Customer.query.filter_by(
        role="customer"
    ).count()

    total_products = Product.query.count()

    available_products = Product.query.filter_by(
        is_available=True
    ).count()

    total_orders = Order.query.count()

    pending_orders = Order.query.filter_by(
        status="pending"
    ).count()

    confirmed_orders = Order.query.filter_by(
        status="confirmed"
    ).count()

    preparing_orders = Order.query.filter_by(
        status="preparing"
    ).count()

    out_for_delivery = Order.query.filter_by(
        status="out_for_delivery"
    ).count()

    delivered_orders = Order.query.filter_by(
        status="delivered"
    ).count()

    cancelled_orders = Order.query.filter_by(
        status="cancelled"
    ).count()

    rejected_orders = Order.query.filter_by(
        status="rejected"
    ).count()

    delivered_order_value = db.session.query(
        func.sum(Order.total_amount)
    ).filter_by(
        status="delivered"
    ).scalar()

    return jsonify({

        "total_customers": total_customers,

        "total_products": total_products,

        "available_products": available_products,

        "total_orders": total_orders,

        "pending_orders": pending_orders,

        "confirmed_orders": confirmed_orders,

        "preparing_orders": preparing_orders,

        "out_for_delivery": out_for_delivery,

        "delivered_orders": delivered_orders,

        "cancelled_orders": cancelled_orders,

        "rejected_orders": rejected_orders,

        "delivered_order_value": str(
            delivered_order_value or Decimal("0.00")
        )

    }), 200

@admin_bp.route("/feedback", methods=["GET"])
@require_admin
def get_all_feedback():

    reviews = Feedback.query.order_by(
        Feedback.created_at.desc()
    ).all()

    results = []

    for review in reviews:

        feedback_data = review.to_dict()

        feedback_data["customer"] = (
            review.order.customer.to_dict()
        )

        results.append(feedback_data)

    return jsonify(results), 200

@admin_bp.route("/feedback/stats", methods=["GET"])
@require_admin
def get_feedback_stats():

    total_reviews = Feedback.query.count()

    average_rating = db.session.query(
        func.avg(Feedback.rating)
    ).scalar()

    rating_counts = db.session.query(
        Feedback.rating,
        func.count(Feedback.id)
    ).group_by(
        Feedback.rating
    ).all()

    distribution = {
        str(rating): 0
        for rating in range(1, 6)
    }

    for rating, count in rating_counts:

        distribution[str(rating)] = count

    positive_reviews = (
        distribution["4"] +
        distribution["5"]
    )

    positive_percentage = (
        round(
            positive_reviews / total_reviews * 100,
            2
        )
        if total_reviews else None
    )

    return jsonify({

        "total_reviews": total_reviews,

        "average_rating": (
            round(float(average_rating), 2)
            if average_rating is not None else None
        ),

        "rating_distribution": distribution,

        "positive_feedback_percentage": positive_percentage

    }), 200