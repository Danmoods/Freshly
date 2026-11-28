import {
    Users,
    Package,
    ShoppingBag,
    Clock,
    CheckCircle,
    Wallet
} from "lucide-react";

import OrderStatus from "../../components/OrderStatus";

import { formatCurrency } from "../../utils/orderUtils";


function AdminOverview({ dashboard, orders, onViewOrders }) {

    const statistics = [

        {
            label: "Total customers",
            value: dashboard.total_customers,
            icon: Users
        },

        {
            label: "Total products",
            value: dashboard.total_products,
            icon: Package
        },

        {
            label: "Total orders",
            value: dashboard.total_orders,
            icon: ShoppingBag
        },

        {
            label: "Pending orders",
            value: dashboard.pending_orders,
            icon: Clock
        },

        {
            label: "Delivered orders",
            value: dashboard.delivered_orders,
            icon: CheckCircle
        },

        {
            label: "Delivered order value",
            value: formatCurrency(
                dashboard.delivered_order_value
            ),
            icon: Wallet
        }

    ];


    return (

        <>

            <section className="admin-stats">

                {statistics.map(stat => {

                    const Icon = stat.icon;

                    return (

                        <article
                            className="admin-stat"
                            key={stat.label}
                        >

                            <div className="admin-stat-icon">

                                <Icon size={22} />

                            </div>

                            <p>{stat.label}</p>

                            <strong>{stat.value}</strong>

                        </article>

                    );
                })}

            </section>


            <section className="admin-panel">

                <div className="admin-panel-heading">

                    <div>

                        <p className="eyebrow">
                            BUSINESS ACTIVITY
                        </p>

                        <h2>Recent orders.</h2>

                    </div>


                    <button
                        className="button order-outline"
                        onClick={onViewOrders}
                    >
                        View all orders →
                    </button>

                </div>


                <div className="admin-table-wrap">

                    <table className="admin-table">

                        <thead>

                            <tr>
                                <th>Reference</th>
                                <th>Customer</th>
                                <th>Items total</th>
                                <th>Status</th>
                            </tr>

                        </thead>

                        <tbody>

                            {orders.slice(0, 5).map(order => (

                                <tr key={order.id}>

                                    <td>#{order.id}</td>

                                    <td>
                                        {order.customer?.full_name}
                                    </td>

                                    <td>
                                        {formatCurrency(
                                            order.total_amount
                                        )}
                                    </td>

                                    <td>

                                        <OrderStatus
                                            status={order.status}
                                        />

                                    </td>

                                </tr>

                            ))}

                        </tbody>

                    </table>

                    {orders.length === 0 && (

                        <p className="empty-state">
                            No customer orders yet.
                        </p>

                    )}

                </div>

            </section>

        </>
    );
}

export default AdminOverview;