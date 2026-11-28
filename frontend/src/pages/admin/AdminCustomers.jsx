import { useState } from "react";

import { Users, Phone, UserCheck } from "lucide-react";

import { useAdminData } from "../../hooks/useAdminData";

import { getCustomers } from "../../services/adminService";

import {
    formatCurrency,
    formatDate
} from "../../utils/orderUtils";

import OrderStatus from "../../components/OrderStatus";


function AdminCustomers({ orders = [], refreshKey }) {

    const {
        data: customers,
        loading,
        error
    } = useAdminData(getCustomers, refreshKey);


    const [search, setSearch] = useState("");

    const [selectedCustomer, setSelectedCustomer] =
        useState(null);


    // Filter customers

    const filteredCustomers = customers.filter(customer => {

        const term = search.trim().toLowerCase();

        return (

            customer.full_name.toLowerCase().includes(term) ||

            customer.phone_number.includes(term)

        );

    });


    // Retrieve orders belonging to a customer

    function getOrdersForCustomer(customerId) {

        return orders.filter(order =>

            order.customer_id === customerId

        );
    }


    const activeCustomers = customers.filter(
        customer => customer.is_active
    ).length;


    const selectedOrders =
        selectedCustomer !== null

            ? getOrdersForCustomer(selectedCustomer)

            : [];


    if (loading) {

        return (
            <p className="empty-state">
                Loading customers...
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

        <div className="admin-customers">

            <section className="admin-stats customer-stats">

                <article className="admin-stat">

                    <div className="admin-stat-icon">
                        <Users size={22} />
                    </div>

                    <p>Registered customers</p>

                    <strong>{customers.length}</strong>

                </article>


                <article className="admin-stat">

                    <div className="admin-stat-icon">
                        <UserCheck size={22} />
                    </div>

                    <p>Active accounts</p>

                    <strong>{activeCustomers}</strong>

                </article>

            </section>


            <section className="admin-panel">

                <div className="admin-panel-heading">

                    <div>

                        <p className="eyebrow">
                            YOUR FRESH COMMUNITY
                        </p>

                        <h2>
                            Meet your <em>customers.</em>
                        </h2>

                    </div>

                    <span>
                        {filteredCustomers.length} customers
                    </span>

                </div>


                <div className="admin-toolbar">

                    <input
                        type="search"
                        placeholder="Search customer name or phone..."
                        aria-label="Search customers"
                        value={search}
                        onChange={event =>
                            setSearch(event.target.value)
                        }
                    />

                </div>


                <div className="admin-table-wrap">

                    <table className="admin-table">

                        <thead>

                            <tr>

                                <th>Customer</th>
                                <th>Phone number</th>
                                <th>Registered</th>
                                <th>Orders</th>
                                <th>Status</th>
                                <th>Action</th>

                            </tr>

                        </thead>


                        <tbody>

                            {filteredCustomers.map(customer => (

                                <tr key={customer.id}>

                                    <td>

                                        <div className="customer-identity">

                                            <span className="customer-avatar">

                                                {customer.full_name
                                                    .charAt(0)
                                                    .toUpperCase()}

                                            </span>

                                            <strong>
                                                {customer.full_name}
                                            </strong>

                                        </div>

                                    </td>


                                    <td>

                                        <a
                                            className="customer-phone"
                                            href={`tel:${customer.phone_number}`}
                                        >

                                            <Phone size={14} />

                                            {customer.phone_number}

                                        </a>

                                    </td>


                                    <td>

                                        {formatDate(
                                            customer.created_at?.slice(0, 10)
                                        )}

                                    </td>


                                    <td>

                                        {getOrdersForCustomer(
                                            customer.id
                                        ).length}

                                    </td>


                                    <td>

                                        <span className={`order-status ${
                                            customer.is_active
                                                ? "status-delivered"
                                                : "status-cancelled"
                                        }`}>

                                            <span className="status-dot" />

                                            {customer.is_active
                                                ? "Active"
                                                : "Inactive"}

                                        </span>

                                    </td>


                                    <td>

                                        <button
                                            className="button order-outline"
                                            aria-expanded={
                                                selectedCustomer === customer.id
                                            }
                                            onClick={() =>

                                                setSelectedCustomer(previous =>

                                                    previous === customer.id
                                                        ? null
                                                        : customer.id
                                                )

                                            }
                                        >

                                            {selectedCustomer === customer.id
                                                ? "Hide orders"
                                                : "View orders"}

                                        </button>

                                    </td>

                                </tr>

                            ))}

                        </tbody>

                    </table>

                </div>


                {filteredCustomers.length === 0 && (

                    <p className="empty-state">
                        No matching customers found.
                    </p>

                )}

            </section>


            {selectedCustomer !== null && (

                <section className="admin-panel customer-history">

                    <div className="admin-panel-heading">

                        <div>

                            <p className="eyebrow">
                                CUSTOMER ACTIVITY
                            </p>

                            <h2>Order history.</h2>

                            <p>

                                {customers.find(customer =>
                                    customer.id === selectedCustomer
                                )?.full_name}

                            </p>

                        </div>


                        <button
                            className="button order-outline"
                            onClick={() => setSelectedCustomer(null)}
                        >

                            Close ×

                        </button>

                    </div>


                    {selectedOrders.length === 0 ? (

                        <p className="empty-state">
                            This customer has not placed any orders.
                        </p>

                    ) : (

                        <div className="customer-history-list">

                            {selectedOrders.map(order => (

                                <article
                                    className="customer-history-item"
                                    key={order.id}
                                >

                                    <div>

                                        <strong>Order #{order.id}</strong>

                                        <p>
                                            {formatDate(order.delivery_date)}
                                        </p>

                                    </div>

                                    <strong>

                                        {formatCurrency(order.total_amount)}

                                    </strong>

                                    <OrderStatus status={order.status} />

                                </article>

                            ))}

                        </div>

                    )}

                </section>

            )}

        </div>
    );
}

export default AdminCustomers;