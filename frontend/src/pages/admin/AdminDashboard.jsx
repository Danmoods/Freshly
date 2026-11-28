import { useState, useEffect, useRef } from "react";

import { Link, useNavigate } from "react-router-dom";

import {
    LayoutDashboard,
    ShoppingBag,
    Package,
    Users,
    Truck,
    Star,
    LogOut,
    Store,
    RefreshCw
} from "lucide-react";

import { useAuth } from "../../context/useAuth";

import {
    getDashboard,
    getAllOrders,
    updateOrderStatus
} from "../../services/adminService";

import { STATUS_LABELS } from "../../utils/orderUtils";

import AdminOverview from "./AdminOverview";
import AdminOrders from "./AdminOrders";
import AdminProducts from "./AdminProducts";
import AdminCustomers from "./AdminCustomers";
import AdminDeliveries from "./AdminDeliveries";
import AdminFeedback from "./AdminFeedback";

import "../../styles/admin.css";


const navigation = [

    {
        id: "overview",
        label: "Overview",
        icon: LayoutDashboard
    },

    {
        id: "orders",
        label: "Orders",
        icon: ShoppingBag
    },

    {
        id: "products",
        label: "Products",
        icon: Package
    },

    {
        id: "customers",
        label: "Customers",
        icon: Users
    },

    {
        id: "deliveries",
        label: "Deliveries",
        icon: Truck
    },

    {
        id: "feedback",
        label: "Feedback",
        icon: Star
    }

];


function AdminDashboard() {

    const navigate = useNavigate();

    const {
        customer,
        token,
        logout
    } = useAuth();


    const [activeSection, setActiveSection] =
        useState("overview");

    const [dashboard, setDashboard] = useState(null);

    const [orders, setOrders] = useState([]);

    const [loading, setLoading] = useState(true);

    const [error, setError] = useState("");

    const [actionError, setActionError] = useState("");

    const [success, setSuccess] = useState("");

    const [updatingId, setUpdatingId] = useState(null);

    const [refreshKey, setRefreshKey] = useState(0);

    const [loggingOut, setLoggingOut] = useState(false);

    const updateLock = useRef(false);


    // Retrieve administrator information

    useEffect(() => {

        let active = true;


        async function loadAdminData() {

            setLoading(true);
            setError("");

            try {

                const [dashboardData, orderData] =
                    await Promise.all([

                        getDashboard(token),

                        getAllOrders(token)

                    ]);


                if (active) {

                    setDashboard(dashboardData);

                    setOrders(orderData);
                }

            } catch (error) {

                if (active) {

                    setError(error.message);
                }

            } finally {

                if (active) {

                    setLoading(false);
                }
            }
        }


        loadAdminData();


        return () => {
            active = false;
        };

    }, [token, refreshKey]);


    // Update order status

    async function handleUpdateStatus(orderId, status) {

        if (updateLock.current || loading) {
            return;
        }


        if (["cancelled", "rejected", "delivered"].includes(status)) {

            const confirmed = window.confirm(

                `Change order #${orderId} to ${STATUS_LABELS[status]}?`

            );

            if (!confirmed) {
                return;
            }
        }


        updateLock.current = true;

        setUpdatingId(orderId);

        setActionError("");
        setSuccess("");


        try {

            const response = await updateOrderStatus(
                orderId,
                status,
                token
            );


            setOrders(previousOrders =>

                previousOrders.map(order =>

                    order.id === orderId

                        ? {
                            ...order,
                            ...response.order
                        }

                        : order

                )
            );


            setSuccess(
                `Order #${orderId} is now ${STATUS_LABELS[status]}.`
            );


            setLoading(true);

            setRefreshKey(previous => previous + 1);

        } catch (error) {

            setActionError(error.message);


            if (error.status === 409 || error.status === 404) {

                setLoading(true);

                setRefreshKey(previous => previous + 1);
            }

        } finally {

            updateLock.current = false;

            setUpdatingId(null);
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


    const currentSection = navigation.find(
        item => item.id === activeSection
    );


    return (

        <div className="admin-layout">

            <aside className="admin-sidebar">

                <Link to="/" className="brand brand-light">

                    <span className="brand-mark">f.</span>

                    <span>

                        FRESHLY

                        <small>ADMIN PORTAL</small>

                    </span>

                </Link>


                <p className="admin-nav-label">

                    MANAGEMENT

                </p>


                <nav aria-label="Administrator navigation">

                    {navigation.map(item => {

                        const Icon = item.icon;

                        return (

                            <button

                                key={item.id}

                                disabled={item.disabled}

                                aria-current={
                                    activeSection === item.id
                                        ? "page"
                                        : undefined
                                }

                                className={`admin-nav-button ${
                                    activeSection === item.id
                                        ? "active"
                                        : ""
                                }`}

                                onClick={() =>
                                    setActiveSection(item.id)
                                }

                            >

                                <Icon size={19} />

                                <span>{item.label}</span>

                            </button>

                        );
                    })}

                </nav>


                <div className="admin-sidebar-bottom">

                    <Link
                        to="/"
                        className="admin-nav-button"
                    >

                        <Store size={19} />

                        <span>View storefront</span>

                    </Link>


                    <button

                        className="admin-nav-button"

                        disabled={
                            loggingOut || updatingId !== null
                        }

                        onClick={handleLogout}

                    >

                        <LogOut size={19} />

                        <span>

                            {loggingOut
                                ? "Logging out..."
                                : "Log out"}

                        </span>

                    </button>

                </div>

            </aside>


            <main className="admin-main">

                <header className="admin-topbar">

                    <span>

                        FRESHLY / {currentSection?.label}

                    </span>


                    <div className="admin-user">

                        <div className="admin-avatar">

                            {customer.full_name.charAt(0).toUpperCase()}

                        </div>

                        <div>

                            <strong>{customer.full_name}</strong>

                            <small>Administrator</small>

                        </div>

                    </div>

                </header>


                <div className="admin-content">

                    <section className="admin-welcome">

                        <div>

                            <p className="eyebrow">

                                YOUR BUSINESS AT A GLANCE

                            </p>

                            <h1>

                                Welcome back, <em>{
                                    customer.full_name.split(" ")[0]
                                }.</em>

                            </h1>

                            <p>

                                Manage your fresh products,
                                customer bookings and business
                                operations.

                            </p>

                        </div>


                        <button

                            className="button order-outline"

                            disabled={
                                loading || updatingId !== null
                            }

                            onClick={() => {

                                setLoading(true);

                                setRefreshKey(
                                    previous => previous + 1
                                );
                            }}

                        >

                            <RefreshCw size={16} />

                            {loading ? "Refreshing..." : "Refresh"}

                        </button>

                    </section>


                    {success && (

                        <p
                            className="dashboard-success"
                            role="status"
                        >
                            {success}
                        </p>

                    )}


                    {actionError && (

                        <p
                            className="dashboard-error"
                            role="alert"
                        >
                            {actionError}
                        </p>

                    )}


                    {activeSection === "products" ? (

                        <AdminProducts
                            refreshKey={refreshKey}
                            onChanged={() =>
                                setRefreshKey(previous => previous + 1)
                            }
                        />

                    ) : loading ? (

                        <p className="empty-state">
                            Loading your business information...
                        </p>

                    ) : error ? (

                        <p className="dashboard-error" role="alert">
                            {error}
                        </p>

                    ) : (

                        <>

                            {activeSection === "overview" && dashboard && (

                                <AdminOverview
                                    dashboard={dashboard}
                                    orders={orders}
                                    onViewOrders={() =>
                                        setActiveSection("orders")
                                    }
                                />

                            )}


                            {activeSection === "orders" && (

                                <AdminOrders
                                    orders={orders}
                                    onUpdateStatus={handleUpdateStatus}
                                    updatingId={updatingId}
                                />

                            )}


                            {activeSection === "customers" && (

                                <AdminCustomers
                                    orders={orders}
                                    refreshKey={refreshKey}
                                />

                            )}


                            {activeSection === "deliveries" && (

                                <AdminDeliveries
                                    refreshKey={refreshKey}
                                    onViewOrders={() =>
                                        setActiveSection("orders")
                                    }
                                />

                            )}

                            {activeSection === "feedback" && (

                                <AdminFeedback
                                    refreshKey={refreshKey}
                                />

                            )}

                        </>

                    )}

                </div>

            </main>

        </div>
    );
}

export default AdminDashboard;