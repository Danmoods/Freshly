import { Navigate } from "react-router-dom";

import { useAuth } from "../context/useAuth";


function AdminRoute({ children }) {

    const {
        isAuthenticated,
        isAdmin,
        loading
    } = useAuth();


    if (loading) {

        return (
            <p className="empty-state">
                Checking administrator permissions...
            </p>
        );
    }


    if (!isAuthenticated) {

        return <Navigate to="/login" replace />;
    }


    if (!isAdmin) {

        return <Navigate to="/account" replace />;
    }


    return children;
}

export default AdminRoute;