import { useState } from "react";

import {
    Link,
    Navigate,
    useNavigate,
    useSearchParams
} from "react-router-dom";

import { useAuth } from "../context/useAuth";


function Login() {

    const navigate = useNavigate();
    const [searchParams] = useSearchParams();

    const nextPage =
        searchParams.get("next") === "checkout"
            ? "/checkout"
            : "/account";

    const {
        login,
        loading,
        isAuthenticated
    } = useAuth();


    const [formData, setFormData] = useState({
        phone_number: "",
        password: ""
    });

    const [error, setError] = useState("");

    const [submitting, setSubmitting] = useState(false);


    function handleChange(event) {

        const { name, value } = event.target;

        setFormData(previous => ({
            ...previous,
            [name]: value
        }));
    }


    async function handleSubmit(event) {

        event.preventDefault();

        setError("");

        setSubmitting(true);

        try {

            await login(formData);

            navigate(nextPage, { replace: true });

        } catch (error) {

            setError(error.message);

        } finally {

            setSubmitting(false);
        }
    }


    if (loading) {
        return <p className="empty-state">Checking session...</p>;
    }


    if (isAuthenticated) {
        return <Navigate to={nextPage} replace />;
    }


    return (

        <main className="auth-page">

            <div className="auth-card">

                <Link className="brand" to="/">

                    <span className="brand-mark">f.</span>

                    <span>
                        FRESHLY
                        <small>GOOD THINGS GROW FRESH</small>
                    </span>

                </Link>


                <p className="eyebrow">
                    GOOD TO SEE YOU AGAIN
                </p>

                <h1>
                    Welcome <em>back.</em>
                </h1>

                <p className="auth-intro">
                    Log in to manage your orders and
                    enjoy a little more freshness.
                </p>


                <form onSubmit={handleSubmit}>

                    <div className="form-grid">

                        <label className="full">

                            Phone number

                            <input
                                type="tel"
                                name="phone_number"
                                placeholder="07XX XXX XXX"
                                autoComplete="tel"
                                value={formData.phone_number}
                                onChange={handleChange}
                                required
                            />

                        </label>


                        <label className="full">

                            Password

                            <input
                                type="password"
                                name="password"
                                placeholder="Enter your password"
                                autoComplete="current-password"
                                value={formData.password}
                                onChange={handleChange}
                                required
                            />

                        </label>

                    </div>


                    {error && (

                        <p className="form-error" role="alert">
                            {error}
                        </p>

                    )}


                    <button
                        type="submit"
                        className="button button-dark submit-order"
                        disabled={submitting}
                    >

                        {submitting
                            ? "Logging in..."
                            : "Log in"}

                        <span>→</span>

                    </button>

                </form>


                <p className="auth-switch">

                    New to FRESHLY?{" "}

                    <Link
                        to={
                            nextPage === "/checkout"
                                ? "/register?next=checkout"
                                : "/register"
                        }
                    >
                        Create an account
                    </Link>

                </p>


                <Link to="/" className="text-link">

                    ← Back to the shop

                </Link>

            </div>

        </main>
    );
}

export default Login;