import { useState } from "react";

import {
    Link,
    Navigate,
    useNavigate,
    useSearchParams
} from "react-router-dom";

import { registerCustomer } from "../services/authService";

import { useAuth } from "../context/useAuth";


function Register() {

    const navigate = useNavigate();

    const [searchParams] = useSearchParams();

    const nextPage =
        searchParams.get("next") === "checkout"
            ? "/checkout"
            : "/account";

    const loginPath =
        nextPage === "/checkout"
            ? "/login?next=checkout"
            : "/login";

    const { isAuthenticated, loading } = useAuth();


    const [formData, setFormData] = useState({

        full_name: "",

        phone_number: "",

        password: "",

        confirm_password: ""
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


        if (formData.password.length < 8) {

            setError(
                "Password must contain at least 8 characters."
            );

            return;
        }


        if (
            formData.password !==
            formData.confirm_password
        ) {

            setError("Passwords do not match.");

            return;
        }


        setSubmitting(true);

        try {

            await registerCustomer({

                full_name: formData.full_name,

                phone_number: formData.phone_number,

                password: formData.password
            });

            navigate(loginPath, { replace: true });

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
                    A FRESH LITTLE BEGINNING
                </p>

                <h1>
                    Let's grow <em>fresh.</em>
                </h1>

                <p className="auth-intro">
                    Create your account and start ordering
                    your favourite fresh products.
                </p>


                <form onSubmit={handleSubmit}>

                    <div className="form-grid">

                        <label className="full">

                            Full name

                            <input
                                type="text"
                                name="full_name"
                                placeholder="Your full name"
                                autoComplete="name"
                                value={formData.full_name}
                                onChange={handleChange}
                                maxLength={100}
                                required
                            />

                        </label>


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
                                placeholder="At least 8 characters"
                                autoComplete="new-password"
                                value={formData.password}
                                onChange={handleChange}
                                minLength={8}
                                maxLength={128}
                                required
                            />

                        </label>


                        <label className="full">

                            Confirm password

                            <input
                                type="password"
                                name="confirm_password"
                                placeholder="Repeat your password"
                                autoComplete="new-password"
                                value={formData.confirm_password}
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
                            ? "Creating account..."
                            : "Create account"}

                        <span>→</span>

                    </button>

                </form>


                <p className="auth-switch">

                    Already registered?{" "}

                    <Link to={loginPath}>
                        Log in
                    </Link>

                </p>


                <Link className="text-link" to="/">

                    ← Back to the shop

                </Link>

            </div>

        </main>
    );
}

export default Register;