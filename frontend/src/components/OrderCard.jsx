import { useState } from "react";

import OrderStatus from "./OrderStatus";
import OrderProgress from "./OrderProgress";
import FeedbackForm from "./FeedbackForm";
import StarRating from "./StarRating";

import {
    formatCurrency,
    formatDate,
    formatTime
} from "../utils/orderUtils";


function OrderCard({
    order,
    onCancel,
    cancelling,
    feedback,
    feedbackLoading,
    feedbackError,
    onFeedbackSubmitted
}) {

    const [expanded, setExpanded] = useState(false);
    const [showFeedback, setShowFeedback] = useState(false);


    return (

        <article className="order-card">

            <div className="order-card-header">

                <div>

                    <p className="eyebrow">
                        ORDER REFERENCE
                    </p>

                    <h3>Order #{order.id}</h3>

                </div>

                <OrderStatus status={order.status} />

            </div>


            <div className="order-products">

                {order.items.map(item => (

                    <div
                        className="order-product-row"
                        key={item.id}
                    >

                        <span>

                            {item.product_name} × {item.quantity}

                        </span>

                        <strong>

                            {formatCurrency(item.subtotal)}

                        </strong>

                    </div>

                ))}

            </div>


            <div className="order-overview">

                <div>

                    <span>Delivery date</span>

                    <strong>

                        {formatDate(order.delivery_date)}

                    </strong>

                </div>

                <div>

                    <span>Items total</span>

                    <strong>

                        {formatCurrency(order.total_amount)}

                    </strong>

                </div>

            </div>


            <OrderProgress status={order.status} />


            {expanded && (

                <div className="order-expanded">

                    <h4>Booking details</h4>

                    <p>

                        <strong>Event date:</strong>{" "}
                        {formatDate(order.event_date)}

                    </p>

                    <p>

                        <strong>Event time:</strong>{" "}
                        {formatTime(order.event_time)}

                    </p>

                    <p>

                        <strong>Delivery date:</strong>{" "}
                        {formatDate(order.delivery_date)}

                    </p>

                    <p>

                        <strong>Delivery time:</strong>{" "}
                        {formatTime(order.delivery_time)}

                    </p>

                    <p>

                        <strong>Delivery address:</strong>{" "}
                        {order.delivery_address}

                    </p>

                    <p>

                        <strong>Special instructions:</strong>{" "}
                        {order.special_instructions || "None"}

                    </p>

                    <p>

                        <strong>Delivery fee:</strong>{" "}
                        To be confirmed separately.

                    </p>

                </div>

            )}


            <div className="order-actions">

                <button

                    className="button order-outline"

                    aria-expanded={expanded}

                    onClick={() =>
                        setExpanded(previous => !previous)
                    }

                >

                    {expanded
                        ? "Hide details"
                        : "View details"}

                    <span>{expanded ? "−" : "+"}</span>

                </button>


                {order.status === "pending" && (

                    <button

                        className="cancel-order-button"

                        disabled={cancelling}

                        onClick={() => onCancel(order.id)}

                    >

                        {cancelling
                            ? "Cancelling..."
                            : "Cancel order"}

                    </button>

                )}


                {order.status === "delivered" && (

                    <span className="delivery-complete">

                        ✓ Successfully delivered

                    </span>

                )}

            </div>

            
            {order.status === "delivered" && (

                <section className="order-feedback">

                    {feedbackLoading ? (

                        <p>Checking feedback...</p>

                    ) : feedbackError ? (

                        <p className="dashboard-error">

                            Unable to retrieve your review.
                            Please refresh your orders.

                        </p>

                    ) : feedback ? (

                        <div className="submitted-feedback">

                            <p className="eyebrow">
                                YOUR REVIEW
                            </p>

                            <StarRating
                                rating={feedback.rating}
                                readOnly
                            />

                            <p>
                                {feedback.comment || "No written comment."}
                            </p>

                            <span className="delivery-complete">

                                ✓ Thank you for your feedback!

                            </span>

                        </div>

                    ) : showFeedback ? (

                        <FeedbackForm
                            orderId={order.id}
                            onClose={() => setShowFeedback(false)}
                            onSubmitted={review => {

                                onFeedbackSubmitted(review);

                                setShowFeedback(false);

                            }}
                        />

                    ) : (

                        <button
                            className="button order-outline"
                            onClick={() => setShowFeedback(true)}
                        >

                            ★ Rate your experience

                        </button>

                    )}

                </section>

            )}

        </article>
    );
}

export default OrderCard;