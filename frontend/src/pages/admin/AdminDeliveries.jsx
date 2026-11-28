import { useState } from "react";

import {
    Truck,
    CalendarDays,
    MapPin,
    Clock,
    Phone
} from "lucide-react";

import { useAdminData } from "../../hooks/useAdminData";

import { getUpcomingDeliveries } from "../../services/adminService";

import {
    formatDate,
    formatTime,
    formatCurrency
} from "../../utils/orderUtils";

import OrderStatus from "../../components/OrderStatus";


function AdminDeliveries({ refreshKey, onViewOrders }) {

    const {
        data: deliveries,
        loading,
        error
    } = useAdminData(getUpcomingDeliveries, refreshKey);


    const [search, setSearch] = useState("");

    const [selectedDate, setSelectedDate] = useState("");


    // Search and filter deliveries

    const filteredDeliveries = deliveries.filter(order => {

        const term = search.trim().toLowerCase();

        const matchesSearch =

            String(order.id).includes(term) ||

            (order.customer?.full_name || "")
                .toLowerCase()
                .includes(term) ||

            (order.delivery_address || "")
                .toLowerCase()
                .includes(term);


        const matchesDate =

            !selectedDate ||

            order.delivery_date === selectedDate;


        return matchesSearch && matchesDate;

    });


    // Group deliveries by date

    const groupedDeliveries = filteredDeliveries.reduce(

        (groups, order) => {

            const date = order.delivery_date;

            if (!groups[date]) {
                groups[date] = [];
            }

            groups[date].push(order);

            return groups;

        },

        {}
    );


    const dispatchedOrders = deliveries.filter(

        order => order.status === "out_for_delivery"

    ).length;


    if (loading) {

        return (
            <p className="empty-state">
                Loading delivery schedule...
            </p>
        );
    }


    if (error) {

        return (
            <p className="dashboard-error" role="alert">
                {error}
            </p>
        );
    }


    return (

        <div className="admin-deliveries">

            <section className="admin-stats customer-stats">

                <article className="admin-stat">

                    <div className="admin-stat-icon">
                        <CalendarDays size={22} />
                    </div>

                    <p>Scheduled deliveries</p>

                    <strong>{deliveries.length}</strong>

                </article>


                <article className="admin-stat">

                    <div className="admin-stat-icon">
                        <Truck size={22} />
                    </div>

                    <p>Currently on the way</p>

                    <strong>{dispatchedOrders}</strong>

                </article>

            </section>


            <section className="admin-panel">

                <div className="admin-panel-heading">

                    <div>

                        <p className="eyebrow">
                            FRESHNESS ON THE MOVE
                        </p>

                        <h2>
                            Delivery <em>schedule.</em>
                        </h2>

                    </div>

                    <button
                        className="button order-outline"
                        onClick={onViewOrders}
                    >

                        Manage orders →

                    </button>

                </div>


                <div className="admin-toolbar">

                    <input
                        type="search"
                        placeholder="Search customer, address or order..."
                        aria-label="Search deliveries"
                        value={search}
                        onChange={event =>
                            setSearch(event.target.value)
                        }
                    />


                    <input
                        type="date"
                        aria-label="Filter by delivery date"
                        value={selectedDate}
                        onChange={event =>
                            setSelectedDate(event.target.value)
                        }
                    />


                    <button
                        className="button order-outline"
                        onClick={() => {

                            setSearch("");
                            setSelectedDate("");

                        }}
                    >

                        Reset

                    </button>

                </div>


                {filteredDeliveries.length === 0 ? (

                    <div className="dashboard-empty">

                        <span>✳</span>

                        <h3>No upcoming deliveries.</h3>

                        <p>
                            Confirmed bookings will appear here.
                        </p>

                    </div>

                ) : (

                    Object.entries(groupedDeliveries).map(

                        ([date, dateOrders]) => (

                            <section
                                className="delivery-day"
                                key={date}
                            >

                                <div className="delivery-day-heading">

                                    <CalendarDays size={20} />

                                    <h3>{formatDate(date)}</h3>

                                    <span>
                                        {dateOrders.length} deliveries
                                    </span>

                                </div>


                                <div className="delivery-grid">

                                    {dateOrders.map(order => (

                                        <article
                                            className="delivery-card"
                                            key={order.id}
                                        >

                                            <div className="order-card-header">

                                                <h3>
                                                    Order #{order.id}
                                                </h3>

                                                <OrderStatus
                                                    status={order.status}
                                                />

                                            </div>


                                            <div className="delivery-time">

                                                <Clock size={19} />

                                                <strong>

                                                    {formatTime(
                                                        order.delivery_time
                                                    )}

                                                </strong>

                                            </div>


                                            <div className="delivery-info">

                                                <strong>

                                                    {order.customer?.full_name}

                                                </strong>


                                                <a
                                                    className="customer-phone"
                                                    href={`tel:${order.customer?.phone_number}`}
                                                >

                                                    <Phone size={14} />

                                                    {order.customer?.phone_number}

                                                </a>


                                                <p>

                                                    <MapPin size={17} />

                                                    {order.delivery_address}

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

                                                    </div>

                                                ))}

                                            </div>


                                            <div className="delivery-instructions">

                                                <strong>
                                                    Special instructions
                                                </strong>

                                                <p>

                                                    {order.special_instructions
                                                        || "None"}

                                                </p>

                                            </div>


                                            <div className="subtotal-row">

                                                <span>Items total</span>

                                                <strong>

                                                    {formatCurrency(
                                                        order.total_amount
                                                    )}

                                                </strong>

                                            </div>

                                        </article>

                                    ))}

                                </div>

                            </section>

                        )
                    )

                )}

            </section>

        </div>
    );
}

export default AdminDeliveries;