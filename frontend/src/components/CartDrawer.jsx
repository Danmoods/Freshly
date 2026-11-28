import { useEffect, useRef } from "react";

import { useCart } from "../context/useCart";

import CartItem from "./CartItem";

import { useNavigate } from "react-router-dom";


function CartDrawer() {

    const {
        cart,
        cartCount,
        subtotal,
        isCartOpen,
        closeCart,
        clearCart
    } = useCart();


    const drawerRef = useRef(null);

    const navigate = useNavigate();


    useEffect(() => {

        if (!isCartOpen) {
            return;
        }

        const previousFocus = document.activeElement;

        document.body.classList.add("no-scroll");

        drawerRef.current?.focus();


        function handleKeyDown(event) {

            if (event.key === "Escape") {
                closeCart();
            }

            if (event.key === "Tab") {

                const buttons = drawerRef.current?.querySelectorAll(
                    "button:not(:disabled)"
                );

                if (!buttons?.length) {
                    return;
                }

                const first = buttons[0];
                const last = buttons[buttons.length - 1];

                if (
                    event.shiftKey &&
                    (
                        document.activeElement === first ||
                        document.activeElement === drawerRef.current
                    )
                ) {

                    event.preventDefault();
                    last.focus();

                } else if (
                    !event.shiftKey &&
                    document.activeElement === last
                ) {

                    event.preventDefault();
                    first.focus();
                }
            }
        }


        document.addEventListener("keydown", handleKeyDown);


        return () => {

            document.body.classList.remove("no-scroll");

            document.removeEventListener(
                "keydown",
                handleKeyDown
            );

            previousFocus?.focus();
        };

    }, [isCartOpen, closeCart]);


    if (!isCartOpen) {
        return null;
    }


    return (

        <>

            <div
                className="cart-backdrop"
                onClick={closeCart}
                aria-hidden="true"
            />


            <aside
                className="cart-drawer open"
                role="dialog"
                aria-modal="true"
                aria-label="Shopping bag"
                tabIndex={-1}
                ref={drawerRef}
            >


                <div className="cart-header">

                    <div>

                        <p className="eyebrow">
                            YOUR SELECTION
                        </p>

                        <h2>
                            Your bag <span>({cartCount})</span>
                        </h2>

                    </div>


                    <button
                        className="icon-button"
                        onClick={closeCart}
                        aria-label="Close shopping bag"
                    >

                        ×

                    </button>

                </div>


                <div className="cart-items">

                    {cart.length === 0 ? (

                        <div className="empty-cart">

                            <span>✳</span>

                            <h3>Your bag is empty.</h3>

                            <p>
                                Add a little freshness to your day.
                                Explore our menu to get started.
                            </p>

                            <button
                                className="text-link"
                                onClick={closeCart}
                            >

                                Explore the menu →

                            </button>

                        </div>

                    ) : (

                        cart.map(item => (

                            <CartItem
                                key={item.id}
                                item={item}
                            />

                        ))

                    )}

                </div>


                <div className="cart-footer">

                    <div className="subtotal-row">

                        <span>Subtotal</span>

                        <strong>
                            KSh {subtotal.toFixed(2)}
                        </strong>

                    </div>


                    <p className="cart-small">

                        Delivery fee will be confirmed separately.

                    </p>


                    <button
                        className="button button-dark checkout-open"
                        disabled={cart.length === 0}
                        onClick={() => {

                            closeCart();

                            navigate("/checkout");
                        }}
                    >

                        Continue to checkout <span>→</span>

                    </button>

                    


                    {cart.length > 0 && (

                        <button
                            className="text-button"
                            onClick={clearCart}
                        >

                            Clear bag

                        </button>

                    )}


                    <button
                        className="text-button"
                        onClick={closeCart}
                    >

                        Keep browsing

                    </button>

                </div>

            </aside>

        </>
    );
}

export default CartDrawer;