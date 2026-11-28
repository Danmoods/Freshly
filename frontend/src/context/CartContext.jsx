import { useState, useEffect, useCallback } from "react";
import { CartContext } from "./useCart";


const STORAGE_KEY = "freshly_cart";


function loadCart() {

    try {

        const savedCart = localStorage.getItem(STORAGE_KEY);

        const items = savedCart ? JSON.parse(savedCart) : [];

        if (!Array.isArray(items)) {
            return [];
        }

        return items.filter(item =>
            item &&
            Number.isInteger(item.id) &&
            Number.isInteger(item.quantity) &&
            item.quantity >= 1 &&
            item.quantity <= 100 &&
            Number.isFinite(Number(item.price)) &&
            Number(item.price) > 0
        ).slice(0, 20);

    } catch {

        return [];
    }
}


export function CartProvider({ children }) {

    const [cart, setCart] = useState(loadCart);

    const [isCartOpen, setIsCartOpen] = useState(false);


    // Save cart whenever it changes

    useEffect(() => {

        try {

            localStorage.setItem(
                STORAGE_KEY,
                JSON.stringify(cart)
            );

        } catch (error) {

            console.warn("Unable to save shopping cart", error);
        }

    }, [cart]);


    // Add product to cart

    function addToCart(product) {

        if (!product.is_available) {
            return;
        }

        setCart(previousCart => {

            const existingItem = previousCart.find(
                item => item.id === product.id
            );

            if (existingItem) {

                return previousCart.map(item =>

                    item.id === product.id

                        ? {
                            ...item,
                            ...product,
                            quantity: Math.min(
                                item.quantity + 1,
                                100
                            )
                        }

                        : item
                );
            }

            if (previousCart.length >= 20) {
                return previousCart;
            }

            return [
                ...previousCart,
                {
                    ...product,
                    quantity: 1
                }
            ];

        });

        setIsCartOpen(true);
    }


    // Increase quantity

    function increaseQuantity(productId) {

        setCart(previousCart =>

            previousCart.map(item =>

                item.id === productId

                    ? {
                        ...item,
                        quantity: Math.min(
                            item.quantity + 1,
                            100
                        )
                    }

                    : item
            )
        );
    }


    // Decrease quantity

    function decreaseQuantity(productId) {

        setCart(previousCart =>

            previousCart.map(item =>

                item.id === productId

                    ? {
                        ...item,
                        quantity: item.quantity - 1
                    }

                    : item

            ).filter(item => item.quantity > 0)
        );
    }


    // Remove product

    function removeFromCart(productId) {

        setCart(previousCart =>

            previousCart.filter(
                item => item.id !== productId
            )
        );
    }


    // Clear entire cart

    function clearCart() {

        setCart([]);
    }


    // Calculate total quantity

    const cartCount = cart.reduce(

        (total, item) => total + item.quantity,

        0
    );


    // Calculate subtotal in cents

    const subtotalCents = cart.reduce(

        (total, item) =>

            total +
            Math.round(Number(item.price) * 100) *
            item.quantity,

        0
    );

    const subtotal = subtotalCents / 100;


    function openCart() {

        setIsCartOpen(true);
    }


    const closeCart = useCallback(() => {

        setIsCartOpen(false);

    }, []);


    return (

        <CartContext.Provider
            value={{
                cart,
                cartCount,
                subtotal,
                isCartOpen,
                addToCart,
                increaseQuantity,
                decreaseQuantity,
                removeFromCart,
                clearCart,
                openCart,
                closeCart
            }}
        >

            {children}

        </CartContext.Provider>
    );
}