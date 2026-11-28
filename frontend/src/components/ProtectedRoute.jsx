import {
    Navigate,
    useLocation
} from "react-router-dom";

import { useAuth } from "../context/useAuth";


function ProtectedRoute({ children }) {

    const location = useLocation();

    const {
        isAuthenticated,
        loading
    } = useAuth();


    if (loading) {

        return (
            <p className="empty-state">
                Checking your account...
            </p>
        );
    }


    if (!isAuthenticated) {

        const destination =
            location.pathname === "/checkout"
                ? "/login?next=checkout"
                : "/login";

        return <Navigate to={destination} replace />;
    }


    return children;
}

export default ProtectedRoute;