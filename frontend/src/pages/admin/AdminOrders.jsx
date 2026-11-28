import { useState } from "react";

import OrderStatus from "../../components/OrderStatus";
import OrderProgress from "../../components/OrderProgress";

import {
    formatCurrency,
    formatDate,
    formatTime,
    STATUS_LABELS
} from "../../utils/orderUtils";


const TRANSITIONS = {

    pending: ["confirmed", "rejected", "cancelled"],

    confirmed: ["preparing", "cancelled"],

    preparing: ["out_for_delivery", "cancelled"],

    out_for_delivery: ["delivered"],

    delivered: [],

    cancelled: [],

    rejected: []
};


const ACTION_LABELS = {

    confirmed: "Confirm booking",

    rejected: "Reject booking",

    preparing: "Start preparing",

    out_for_delivery: "Dispatch order",

    delivered: "Mark delivered",

    cancelled: "Cancel order"
};


function AdminOrders({ orders, onUpdateStatus, updatingId }) {

    const [filter, setFilter] = useState("all");

    const [search, setSearch] = useState("");


    const filteredOrders = orders.filter(order => {

        const matchesStatus =
            filter === "all" || order.status === filter;

        const searchTerm = search.trim().toLowerCase();

        const matchesSearch =

            String(order.id).includes(searchTerm) ||

            (order.customer?.full_name || "")
                .toLowerCase()
                .includes(searchTerm) ||

            (order.customer?.phone_number || "")
                .includes(searchTerm);


        return matchesStatus && matchesSearch;
    });


    return (

        <section className="admin-panel">

            <div className="admin-panel-heading">

                <div>

                    <p className="eyebrow">
                        CUSTOMER BOOKINGS
                    </p>

                    <h2>Manage orders.</h2>

                </div>

                <span>
                    {filteredOrders.length} orders
                </span>

            </div>


            <div className="admin-toolbar">

                <input

                    type="search"

                    placeholder="Search name, phone or order ID"

                    aria-label="Search orders"

                    value={search}

                    onChange={event =>
                        setSearch(event.target.value)
                    }

                />


                <select

                    aria-label="Filter orders by status"

                    value={filter}

                    onChange={event =>
                        setFilter(event.target.value)
                    }

                >

                    <option value="all">
                        All statuses
                    </option>

                    {Object.entries(STATUS_LABELS).map(
                        ([value, label]) => (

                            <option
                                key={value}
                                value={value}
                            >
                                {label}
                            </option>

                        )
                    )}

                </select>

            </div>


            <div className="admin-order-list">

                {filteredOrders.length === 0 && (

                    <p className="empty-state">
                        No matching orders found.
                    </p>

                )}


                {filteredOrders.map(order => (

                    <article
                        className="order-card"
                        key={order.id}
                    >

                        <div className="order-card-header">

                            <div>

                                <p className="eyebrow">
                                    ORDER REFERENCE
                                </p>

                                <h3>Order #{order.id}</h3>

                            </div>

                            <OrderStatus
                                status={order.status}
                            />

                        </div>


                        <div className="admin-customer-info">

                            <strong>
                                {order.customer?.full_name}
                            </strong>

                            <p>
                                {order.customer?.phone_number}
                            </p>

                        </div>


                        <div className="order-products">

                            {order.items.map(item => (

                                <div
                                    className="order-product-row"
                                    key={item.id}
                                >

                                    <span>

                                        {item.product_name}
                                        {" × "}
                                        {item.quantity}

                                    </span>

                                    <strong>

                                        {formatCurrency(
                                            item.subtotal
                                        )}

                                    </strong>

                                </div>

                            ))}

                        </div>


                        <div className="order-overview">

                            <div>

                                <span>Delivery schedule</span>

                                <strong>

                                    {formatDate(
                                        order.delivery_date
                                    )}

                                </strong>

                                <span>

                                    {formatTime(
                                        order.delivery_time
                                    )}

                                </span>

                            </div>


                            <div>

                                <span>Items total</span>

                                <strong>

                                    {formatCurrency(
                                        order.total_amount
                                    )}

                                </strong>

                            </div>

                        </div>


                        <details className="admin-booking-details">

                            <summary>
                                View booking details
                            </summary>

                            <p>

                                <strong>Event date:</strong>{" "}

                                {formatDate(order.event_date)}

                            </p>

                            <p>

                                <strong>Event time:</strong>{" "}

                                {formatTime(order.event_time)}

                            </p>

                            <p>

                                <strong>Delivery address:</strong>{" "}

                                {order.delivery_address}

                            </p>

                            <p>

                                <strong>Instructions:</strong>{" "}

                                {order.special_instructions || "None"}

                            </p>

                        </details>


                        <OrderProgress status={order.status} />


                        <div className="admin-order-actions">

                            {(TRANSITIONS[order.status] || []).map(
                                status => (

                                    <button

                                        key={status}

                                        className={
                                            ["rejected", "cancelled"]
                                                .includes(status)

                                                ? "cancel-order-button"

                                                : "button button-dark"
                                        }

                                        disabled={updatingId !== null}

                                        onClick={() =>
                                            onUpdateStatus(
                                                order.id,
                                                status
                                            )
                                        }

                                    >

                                        {updatingId === order.id

                                            ? "Updating..."

                                            : ACTION_LABELS[status]}

                                    </button>

                                )
                            )}

                        </div>

                    </article>

                ))}

            </div>

        </section>
    );
}

export default AdminOrders;