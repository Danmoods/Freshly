from flask import Blueprint, jsonify, request, g

from models import db, Order, Feedback

from routes.auth_routes import require_customer

from sqlalchemy.exc import IntegrityError


feedback_bp = Blueprint("feedback", __name__)

@feedback_bp.route("/", methods=["POST"])
@require_customer
def create_feedback():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Feedback details are required"
        }), 400

    order_id = data.get("order_id")
    rating = data.get("rating")
    comment = data.get("comment")

    # Validate order ID
    if type(order_id) is not int or order_id <= 0:

        return jsonify({
            "error": "Invalid order ID"
        }), 400

    # Validate rating
    if type(rating) is not int or not 1 <= rating <= 5:

        return jsonify({
            "error": "Rating must be between 1 and 5"
        }), 400

    # Validate comment
    if comment is not None:

        if (
            not isinstance(comment, str)
            or len(comment) > 1000
        ):

            return jsonify({
                "error": "Comment must be text of up to 1000 characters"
            }), 400

        comment = comment.strip() or None

    # Verify order ownership
    order = Order.query.filter_by(
        id=order_id,
        customer_id=g.customer.id
    ).first()

    if order is None:

        return jsonify({
            "error": "Order not found"
        }), 404

    # Verify delivery status
    if order.status != "delivered":

        return jsonify({
            "error": "Only delivered orders can be reviewed"
        }), 409

    # Prevent duplicate feedback
    existing_feedback = Feedback.query.filter_by(
        order_id=order_id
    ).first()

    if existing_feedback:

        return jsonify({
            "error": "Feedback has already been submitted for this order"
        }), 409

    # Create feedback
    feedback = Feedback(
        order_id=order_id,
        rating=rating,
        comment=comment
    )

    db.session.add(feedback)

    try:

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify({
            "error": "Feedback could not be saved because of a database constraint"
        }), 409

    return jsonify({
        "message": "Feedback submitted successfully",
        "feedback": feedback.to_dict()
    }), 201


@feedback_bp.route("/", methods=["GET"])
@require_customer
def get_customer_feedback():

    reviews = Feedback.query.join(Order).filter(
        Order.customer_id == g.customer.id
    ).order_by(
        Feedback.created_at.desc()
    ).all()

    return jsonify([
        review.to_dict()
        for review in reviews
    ]), 200