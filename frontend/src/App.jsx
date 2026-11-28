import {
    BrowserRouter,
    Routes,
    Route,
    Navigate
} from "react-router-dom";

import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Account from "./pages/Account";
import Checkout from "./pages/Checkout";

import AdminDashboard from "./pages/admin/AdminDashboard";

import AdminRoute from "./components/AdminRoute";

import { useAuth } from "./context/useAuth";

import ProtectedRoute from "./components/ProtectedRoute";

import { CartProvider } from "./context/CartContext";

import { AuthProvider } from "./context/AuthContext";



function AccountDestination() {

    const { isAdmin } = useAuth();

    if (isAdmin) {

        return <Navigate to="/admin" replace />;
    }

    return <Account />;
}




function App() {

    return (

        <BrowserRouter>

            <AuthProvider>

                <CartProvider>

                    <Routes>

                        <Route
                            path="/"
                            element={<Home />}
                        />

                        <Route
                            path="/login"
                            element={<Login />}
                        />

                        <Route
                            path="/register"
                            element={<Register />}
                        />

                        <Route
                            path="/account"
                            element={
                                <ProtectedRoute>
                                    <AccountDestination />
                                </ProtectedRoute>
                            }
                        />

                        <Route
                            path="/checkout"
                            element={
                                <ProtectedRoute>

                                    <Checkout />

                                </ProtectedRoute>
                            }
                        />

                        <Route
                            path="/admin"
                            element={
                                <AdminRoute>

                                    <AdminDashboard />

                                </AdminRoute>
                            }
                        />

                    </Routes>

                </CartProvider>

            </AuthProvider>

        </BrowserRouter>
    );
}

export default App;