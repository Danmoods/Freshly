import { useState, useEffect } from "react";

import { useAuth } from "../context/useAuth";


export function useAdminData(fetchFunction, refreshKey = 0) {

    const { token } = useAuth();

    const [data, setData] = useState([]);

    const [loading, setLoading] = useState(true);

    const [error, setError] = useState("");


    useEffect(() => {

        let active = true;

        async function loadData() {

            setLoading(true);
            setError("");

            try {

                const response = await fetchFunction(token);

                if (active) {
                    setData(response);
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

        loadData();

        return () => {
            active = false;
        };

    }, [token, fetchFunction, refreshKey]);


    return {
        data,
        loading,
        error
    };
}