import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/useAuth";

function Navbar({ cartCount = 0, onOpenCart }) {

    const [menuOpen, setMenuOpen] = useState(false);

    const {
        isAuthenticated,
        isAdmin,
        loading
    } = useAuth();

    return (
        <>
            <div className="announcement">
                Fresh picks, made in small batches
                <span>✳</span>
                Pre-order for availability
            </div>

            <header className="site-header">

                <a className="brand" href="#home">

                    <span className="brand-mark">f.</span>

                    <span>
                        FRESHLY
                        <small>GOOD THINGS GROW FRESH</small>
                    </span>

                </a>

                <button
                    className="menu-toggle"
                    aria-label="Toggle navigation"
                    aria-expanded={menuOpen}
                    aria-controls="primaryNav"
                    onClick={() => setMenuOpen(prev => !prev)}
                >
                    <span></span>
                    <span></span>
                </button>

                <nav
                    id="primaryNav"
                    className={`nav-links ${menuOpen ? "nav-open" : ""}`}
                    onClick={() => setMenuOpen(false)}
                >

                    <a href="#shop">Shop</a>

                    <a href="#how-it-works">How it works</a>

                    <a href="#about">Our story</a>

                    <a href="#contact">Contact</a>

                    {!loading && (

                        isAuthenticated ? (

                            <Link to={isAdmin ? "/admin" : "/account"}>

                                {isAdmin ? "Admin Dashboard" : "My Account"}

                            </Link>

                        ) : (

                            <Link to="/login">

                                Log in

                            </Link>

                        )

                    )}

                </nav>

                <button
                    className="cart-trigger"
                    onClick={onOpenCart}
                    disabled={!onOpenCart}
                >
                    Bag <span>{cartCount}</span>
                </button>

            </header>
        </>
    );
}

export default Navbar;