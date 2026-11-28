import { useState, useEffect } from "react";

import { Link, useNavigate } from "react-router-dom";

import { useAuth } from "../context/useAuth";

import {
    getCustomerOrders,
    cancelOrder
} from "../services/orderService";

import { ACTIVE_STATUSES } from "../utils/orderUtils";

import OrderCard from "../components/OrderCard";
import { getCustomerFeedback } from "../services/feedbackService";


const filters = [

    { id: "all", label: "All orders" },

    { id: "active", label: "Active" },

    { id: "delivered", label: "Delivered" },

    { id: "cancelled", label: "Cancelled" },

    { id: "rejected", label: "Rejected" }

];


function Account() {

    const navigate = useNavigate();

    const {
        customer,
        token,
        isAdmin,
        logout
    } = useAuth();


    const [orders, setOrders] = useState([]);

    const [loading, setLoading] = useState(true);

    const [loadError, setLoadError] = useState("");

    const [actionError, setActionError] = useState("");

    const [success, setSuccess] = useState("");

    const [selectedFilter, setSelectedFilter] =
        useState("all");

    const [cancellingId, setCancellingId] =
        useState(null);

    const [loggingOut, setLoggingOut] =
        useState(false);

    const [refreshKey, setRefreshKey] = useState(0);

    const [feedback, setFeedback] = useState([]);

    const [feedbackLoading, setFeedbackLoading] = useState(true);

    const [feedbackError, setFeedbackError] = useState("");


    // Retrieve customer orders

    useEffect(() => {

        let active = true;


        async function loadOrders() {

            setLoading(true);
            setLoadError("");

            try {

                const data = await getCustomerOrders(token);

                if (active) {
                    setOrders(data);
                }

            } catch (error) {

                if (active) {

                    setLoadError(
                        error.status === 401
                            ? "Your session has expired. Please log out and log in again."
                            : error.message
                    );
                }

            } finally {

                if (active) {
                    setLoading(false);
                }
            }
        }


        loadOrders();

        return () => {
            active = false;
        };

    }, [token, refreshKey]);


    useEffect(() => {

    let active = true;

    async function loadFeedback() {

        setFeedbackLoading(true);
        setFeedbackError("");

        try {

            const data = await getCustomerFeedback(token);

            if (active) {
                setFeedback(data);
            }

        } catch (error) {

            if (active) {
                setFeedbackError(error.message);
            }

        } finally {

            if (active) {
                setFeedbackLoading(false);
            }
        }
    }

    loadFeedback();

    return () => {
        active = false;
    };

}, [token, refreshKey]);


    // Dashboard statistics

    const totalOrders = orders.length;

    const activeOrders = orders.filter(order =>

        ACTIVE_STATUSES.includes(order.status)

    ).length;


    const deliveredOrders = orders.filter(order =>

        order.status === "delivered"

    ).length;


    const cancelledOrders = orders.filter(order =>

        order.status === "cancelled"

    ).length;


    // Filter orders

    const filteredOrders = orders.filter(order => {

        if (selectedFilter === "all") {
            return true;
        }

        if (selectedFilter === "active") {
            return ACTIVE_STATUSES.includes(order.status);
        }

        return order.status === selectedFilter;
    });

    function handleFeedbackSubmitted(review) {

    setFeedback(previous => [

        ...previous.filter(
            item => item.order_id !== review.order_id
        ),

        review

    ]);

    setSuccess("Thank you for sharing your fresh experience!");
}


    // Cancel customer order

    async function handleCancel(orderId) {

        if (cancellingId !== null || loading) {
            return;
        }


        const confirmed = window.confirm(

            `Are you sure you want to cancel order #${orderId}?`

        );


        if (!confirmed) {
            return;
        }


        setActionError("");
        setSuccess("");
        setCancellingId(orderId);


        try {

            await cancelOrder(orderId, token);


            setOrders(previousOrders =>

                previousOrders.map(order =>

                    order.id === orderId

                        ? {
                            ...order,
                            status: "cancelled"
                        }

                        : order

                )
            );


            setSuccess(
                `Order #${orderId} has been cancelled successfully.`
            );

        } catch (error) {

            setActionError(error.message);

            if (error.status === 409 || error.status === 404) {

                setRefreshKey(previous => previous + 1);

            }

        } finally {

            setCancellingId(null);
        }
    }


    // Logout

    async function handleLogout() {

        setLoggingOut(true);
        setActionError("");

        try {

            await logout();

            navigate("/", { replace: true });

        } catch (error) {

            setActionError(error.message);

        } finally {

            setLoggingOut(false);
        }
    }


    const statistics = [

        {
            label: "Total orders",
            value: totalOrders,
            icon: "✳"
        },

        {
            label: "Active orders",
            value: activeOrders,
            icon: "↗"
        },

        {
            label: "Delivered",
            value: deliveredOrders,
            icon: "✓"
        },

        {
            label: "Cancelled",
            value: cancelledOrders,
            icon: "×"
        }

    ];


    return (

        <div className="customer-dashboard">

            <header className="account-header">

                <Link to="/" className="brand">

                    <span className="brand-mark">f.</span>

                    <span>

                        FRESHLY

                        <small>
                            GOOD THINGS GROW FRESH
                        </small>

                    </span>

                </Link>


                <div className="account-navigation">

                    <Link to="/" className="text-link">

                        Continue shopping →

                    </Link>


                    <button

                        className="button order-outline"

                        onClick={handleLogout}

                        disabled={loggingOut || cancellingId !== null}

                    >

                        {loggingOut
                            ? "Logging out..."
                            : "Log out"}

                    </button>

                </div>

            </header>


            <main className="dashboard-content">

                <section className="dashboard-welcome">

                    <div>

                        <p className="eyebrow">

                            YOUR FRESH LITTLE SPACE

                        </p>

                        <h1>

                            Hello, <em>{
                                customer.full_name.split(" ")[0]
                            }.</em>

                        </h1>

                        <p>

                            A little freshness for every occasion.
                            Manage your bookings and keep track
                            of your orders here.

                        </p>

                    </div>


                    <div className="profile-card">

                        <p className="eyebrow">

                            YOUR PROFILE

                        </p>

                        <strong>{customer.full_name}</strong>

                        <p>{customer.phone_number}</p>

                        <span className="profile-role">

                            {isAdmin ? "Administrator" : "Customer"}

                        </span>

                    </div>

                </section>


                {isAdmin && (

                    <div className="booking-notice">

                        You are signed in as an administrator.
                        Your business management dashboard
                        will be available in the next phase.

                    </div>

                )}


                <section
                    className="dashboard-stats"
                    aria-label="Order statistics"
                >

                    {statistics.map(stat => (

                        <article
                            className="dashboard-stat"
                            key={stat.label}
                        >

                            <span className="stat-icon">

                                {stat.icon}

                            </span>

                            <p>{stat.label}</p>

                            <strong>

                                {loading || loadError
                                    ? "—"
                                    : stat.value}

                            </strong>

                        </article>

                    ))}

                </section>


                <section className="dashboard-orders">

                    <div className="dashboard-section-heading">

                        <div>

                            <p className="eyebrow">

                                YOUR BOOKINGS

                            </p>

                            <h2>

                                My <em>orders.</em>

                            </h2>

                        </div>


                        <button

                            className="button order-outline"

                            disabled={
                                loading || cancellingId !== null
                            }

                            onClick={() =>
                                setRefreshKey(previous => previous + 1)
                            }

                        >

                            {loading ? "Refreshing..." : "Refresh ↻"}

                        </button>

                    </div>


                    <div
                        className="category-tabs order-filters"
                        role="group"
                        aria-label="Filter orders"
                    >

                        {filters.map(filter => (

                            <button

                                key={filter.id}

                                className={`filter-btn ${
                                    selectedFilter === filter.id
                                        ? "active"
                                        : ""
                                }`}

                                aria-pressed={
                                    selectedFilter === filter.id
                                }

                                onClick={() =>
                                    setSelectedFilter(filter.id)
                                }

                            >

                                {filter.label}

                            </button>

                        ))}

                    </div>


                    {success && (

                        <p
                            className="dashboard-success"
                            role="status"
                        >

                            {success}

                        </p>

                    )}


                    {actionError && (

                        <p className="dashboard-error" role="alert">

                            {actionError}

                        </p>

                    )}


                    {loading ? (

                        <p className="empty-state">

                            Loading your fresh orders...

                        </p>

                    ) : loadError ? (

                        <div className="dashboard-error" role="alert">

                            {loadError}

                        </div>

                    ) : filteredOrders.length === 0 ? (

                        <div className="dashboard-empty">

                            <span>✳</span>

                            <h3>No orders here yet.</h3>

                            <p>

                                {orders.length === 0
                                    ? "Your fresh little journey starts with your first order."
                                    : "There are no orders matching this filter."}

                            </p>

                            <Link
                                to="/"
                                className="button button-dark"
                            >

                                Explore the menu ↗

                            </Link>

                        </div>

                    ) : (

                        <div className="order-list">

                            {filteredOrders.map(order => (

                                <OrderCard

                                    key={order.id}

                                    order={order}

                                    onCancel={handleCancel}

                                    cancelling={cancellingId === order.id}

                                    feedback={feedback.find(
                                        review => review.order_id === order.id
                                    )}

                                    feedbackLoading={feedbackLoading}

                                    feedbackError={feedbackError}

                                    onFeedbackSubmitted={handleFeedbackSubmitted}

                                />

                            ))}

                        </div>

                    )}

                </section>

            </main>

        </div>
    );
}

export default Account;