import { useState, useEffect, useRef } from "react";

import { Link } from "react-router-dom";

import { useCart } from "../context/useCart";
import { useAuth } from "../context/useAuth";

import {
    getBookingInfo,
    createOrder
} from "../services/orderService";

import { getProducts } from "../services/productService";


function Checkout() {

    const { cart, clearCart } = useCart();

    const { customer, token } = useAuth();


    const [bookingInfo, setBookingInfo] = useState(null);

    const [reviewItems, setReviewItems] = useState([]);

    const [loading, setLoading] = useState(true);

    const [submitting, setSubmitting] = useState(false);

    const [error, setError] = useState("");

    const [loadError, setLoadError] = useState("");

    const [completedOrder, setCompletedOrder] = useState(null);

    const submitLock = useRef(false);


    const [formData, setFormData] = useState({

        event_date: "",

        event_time: "",

        delivery_date: "",

        delivery_time: "",

        delivery_address: "",

        special_instructions: ""
    });


    // Retrieve booking information and current products

    useEffect(() => {

        let active = true;

        async function prepareCheckout() {

            setLoading(true);
            setLoadError("");

            try {

                const [booking, products] = await Promise.all([
                    getBookingInfo(),
                    getProducts()
                ]);


                const updatedItems = cart.map(item => {

                    const product = products.find(
                        product => product.id === item.id
                    );

                    if (!product || !product.is_available) {

                        throw new Error(
                            `${item.name} is no longer available. Please update your bag.`
                        );
                    }

                    return {
                        ...product,
                        quantity: item.quantity
                    };
                });


                if (active) {

                    setBookingInfo(booking);

                    setReviewItems(updatedItems);
                }

            } catch (error) {

                if (active) {
                    setLoadError(error.message);
                }

            } finally {

                if (active) {
                    setLoading(false);
                }
            }
        }

        prepareCheckout();

        return () => {
            active = false;
        };

    }, [cart]);


    // Calculate current subtotal

    const subtotal = reviewItems.reduce(

        (total, item) =>

            total +
            Math.round(Number(item.price) * 100) *
            item.quantity,

        0

    ) / 100;


    // Handle form inputs

    function handleChange(event) {

        const { name, value } = event.target;

        setFormData(previous => ({

            ...previous,

            [name]: value

        }));
    }


    // Submit order

    async function handleSubmit(event) {

        event.preventDefault();

        if (
            submitLock.current ||
            loading ||
            loadError ||
            !bookingInfo ||
            reviewItems.length === 0
        ) {
            return;
        }

        setError("");


        if (
            formData.delivery_date <
            bookingInfo.minimum_delivery_date
        ) {

            setError(
                "Orders must be placed at least two days before delivery."
            );

            return;
        }


        const eventDateTime =
            `${formData.event_date}T${formData.event_time}`;

        const deliveryDateTime =
            `${formData.delivery_date}T${formData.delivery_time}`;


        if (deliveryDateTime > eventDateTime) {

            setError(
                "Delivery cannot occur after the event starts."
            );

            return;
        }


        const orderData = {

            ...formData,

            delivery_address:
                formData.delivery_address.trim(),

            items: reviewItems.map(item => ({

                product_id: item.id,

                quantity: item.quantity

            }))
        };


        submitLock.current = true;
        setSubmitting(true);


        try {

            const response = await createOrder(
                orderData,
                token
            );

            setCompletedOrder(response.order);

            clearCart();

        } catch (error) {

            if (error.status === 401) {

                setError(
                    "Your session has expired. Please log out and log in again. Your bag will be preserved."
                );

            } else if (!error.status || error.status >= 500) {

                setError(
                    "We could not confirm the order result. Check whether your order was saved before submitting again."
                );

            } else {

                setError(error.message);
            }

        } finally {

            submitLock.current = false;
            setSubmitting(false);
        }
    }


    // Successful order

    if (completedOrder) {

        return (

            <main className="checkout-page">

                <div className="checkout-card order-success">

                    <div className="success-icon">✓</div>

                    <p className="eyebrow">
                        A LITTLE FRESHNESS IS ON THE WAY
                    </p>

                    <h1>
                        Order <em>received.</em>
                    </h1>

                    <p>
                        Thank you for choosing FRESHLY.
                        Your order is awaiting confirmation.
                    </p>

                    <div className="order-receipt">

                        <p>
                            <strong>Order reference:</strong>{" "}
                            #{completedOrder.id}
                        </p>

                        <p>
                            <strong>Items total:</strong>{" "}
                            KSh {completedOrder.total_amount}
                        </p>

                        <p>
                            <strong>Delivery date:</strong>{" "}
                            {completedOrder.delivery_date}
                        </p>

                        <p>
                            <strong>Status:</strong>{" "}
                            {completedOrder.status}
                        </p>

                    </div>

                    <Link
                        to="/account"
                        className="button button-dark"
                    >
                        My account <span>→</span>
                    </Link>

                    <Link to="/" className="text-link">

                        Continue shopping

                    </Link>

                </div>

            </main>
        );
    }


    // Empty bag

    if (cart.length === 0) {

        return (

            <main className="checkout-page">

                <div className="checkout-card order-success">

                    <h1>Your bag is <em>empty.</em></h1>

                    <Link to="/" className="button button-dark">

                        Explore the menu →

                    </Link>

                </div>

            </main>
        );
    }


    // Checkout form

    return (

        <main className="checkout-page">

            <div className="checkout-card">

                <div className="checkout-head">

                    <div>

                        <p className="eyebrow">
                            ALMOST THERE
                        </p>

                        <h2>Order details</h2>

                    </div>

                    <Link
                        to="/"
                        className="icon-button checkout-close"
                        aria-label="Return to shop"
                    >
                        ×
                    </Link>

                </div>


                <form onSubmit={handleSubmit}>

                    <div className="checkout-customer">

                        <p>
                            Ordering as
                            <strong> {customer.full_name}</strong>
                        </p>

                        <p>{customer.phone_number}</p>

                    </div>


                    {loading && (

                        <p>Preparing your checkout...</p>

                    )}


                    {loadError && (

                        <p className="form-error" role="alert">
                            {loadError}
                        </p>

                    )}


                    {bookingInfo && (

                        <div className="booking-notice">

                            Orders must be placed at least{" "}
                            {bookingInfo.advance_booking_days} days
                            before delivery.

                            <br />

                            Earliest delivery:{" "}

                            <strong>
                                {bookingInfo.minimum_delivery_date}
                            </strong>

                        </div>

                    )}


                    <div className="form-grid">

                        <label>

                            Event date

                            <input
                                type="date"
                                name="event_date"
                                min={bookingInfo?.minimum_delivery_date}
                                value={formData.event_date}
                                onChange={handleChange}
                                required
                            />

                        </label>


                        <label>

                            Event time

                            <input
                                type="time"
                                name="event_time"
                                value={formData.event_time}
                                onChange={handleChange}
                                required
                            />

                        </label>


                        <label>

                            Delivery date

                            <input
                                type="date"
                                name="delivery_date"
                                min={bookingInfo?.minimum_delivery_date}
                                max={formData.event_date || undefined}
                                value={formData.delivery_date}
                                onChange={handleChange}
                                required
                            />

                        </label>


                        <label>

                            Delivery time

                            <input
                                type="time"
                                name="delivery_time"
                                value={formData.delivery_time}
                                onChange={handleChange}
                                required
                            />

                        </label>


                        <label className="full">

                            Delivery address / landmark

                            <input
                                type="text"
                                name="delivery_address"
                                placeholder="Estate, building or nearby landmark"
                                value={formData.delivery_address}
                                onChange={handleChange}
                                maxLength={250}
                                required
                            />

                        </label>


                        <label className="full">

                            Special instructions (optional)

                            <textarea
                                name="special_instructions"
                                placeholder="Deliver chilled, include cups..."
                                rows={4}
                                maxLength={500}
                                value={formData.special_instructions}
                                onChange={handleChange}
                            />

                        </label>

                    </div>


                    <div className="checkout-summary">

                        <h3>Your selection</h3>

                        {reviewItems.map(item => (

                            <div
                                className="subtotal-row"
                                key={item.id}
                            >

                                <span>
                                    {item.name} × {item.quantity}
                                </span>

                                <strong>

                                    KSh {
                                        (
                                            Math.round(Number(item.price) * 100) *
                                            item.quantity / 100
                                        ).toFixed(2)
                                    }

                                </strong>

                            </div>

                        ))}


                        <div className="subtotal-row">

                            <span>Items subtotal</span>

                            <strong>
                                KSh {subtotal.toFixed(2)}
                            </strong>

                        </div>


                        <div className="subtotal-row">

                            <span>Delivery fee</span>

                            <strong>To be confirmed</strong>

                        </div>


                        <div className="subtotal-row total-row">

                            <span>Estimated total</span>

                            <strong>
                                KSh {subtotal.toFixed(2)} + delivery
                            </strong>

                        </div>

                    </div>


                    {error && (

                        <p className="form-error" role="alert">
                            {error}
                        </p>

                    )}


                    <button

                        type="submit"

                        className="button button-dark submit-order"

                        disabled={
                            loading ||
                            submitting ||
                            Boolean(loadError) ||
                            !bookingInfo ||
                            reviewItems.length === 0
                        }

                    >

                        {submitting
                            ? "Submitting your order..."
                            : "Place order"}

                        <span>→</span>

                    </button>


                    <p className="checkout-disclaimer">

                        This is an order request, not a payment
                        or confirmed booking. FRESHLY will
                        confirm availability, delivery fees
                        and payment instructions.

                    </p>

                </form>

            </div>

        </main>
    );
}

export default Checkout;