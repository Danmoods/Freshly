import { useState, useEffect } from "react";

import { AuthContext } from "./useAuth";

import {
    loginCustomer,
    logoutCustomer,
    getCurrentCustomer
} from "../services/authService";


const TOKEN_KEY = "freshly_token";


export function AuthProvider({ children }) {

    const [customer, setCustomer] = useState(null);

    const [token, setToken] = useState(null);

    const [loading, setLoading] = useState(true);


    // Restore authentication after refreshing

    useEffect(() => {

        let active = true;

        async function restoreSession() {

            try {

                const savedToken =
                    sessionStorage.getItem(TOKEN_KEY);

                if (!savedToken) {
                    return;
                }

                const data =
                    await getCurrentCustomer(savedToken);

                if (active) {

                    setCustomer(data.customer);
                    setToken(savedToken);
                }

            } catch {

                if (active) {

                    sessionStorage.removeItem(TOKEN_KEY);

                    setCustomer(null);
                    setToken(null);
                }

            } finally {

                if (active) {
                    setLoading(false);
                }
            }
        }

        restoreSession();

        return () => {
            active = false;
        };

    }, []);


    // Login

    async function login(credentials) {

        const data = await loginCustomer(credentials);

        sessionStorage.setItem(
            TOKEN_KEY,
            data.token
        );

        setToken(data.token);

        setCustomer(data.customer);

        return data.customer;
    }


    // Logout

    async function logout() {

        if (token) {

            try {

                await logoutCustomer(token);

            } catch (error) {

                if (error.status !== 401) {
                    throw error;
                }
            }
        }

        sessionStorage.removeItem(TOKEN_KEY);

        setToken(null);

        setCustomer(null);
    }


    const isAuthenticated = Boolean(customer && token);

    const isAdmin = customer?.role === "admin";


    return (

        <AuthContext.Provider
            value={{
                customer,
                token,
                loading,
                isAuthenticated,
                isAdmin,
                login,
                logout
            }}
        >

            {children}

        </AuthContext.Provider>
    );
}