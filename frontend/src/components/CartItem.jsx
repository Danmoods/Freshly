import { useCart } from "../context/useCart";


function CartItem({ item }) {

    const {
        increaseQuantity,
        decreaseQuantity,
        removeFromCart
    } = useCart();


    const itemTotal =
        Math.round(Number(item.price) * 100) *
        item.quantity / 100;


    return (

        <article className="cart-item">

            {item.image_url ? (

                <img
                    src={item.image_url}
                    alt={item.name}
                />

            ) : (

                <div className="cart-image-placeholder">
                    ✳
                </div>

            )}


            <div>

                <h3>{item.name}</h3>

                <p>
                    {item.size} · KSh {Number(item.price).toFixed(2)}
                </p>


                <div className="quantity-control">

                    <button
                        type="button"
                        aria-label={`Decrease ${item.name} quantity`}
                        onClick={() =>
                            decreaseQuantity(item.id)
                        }
                    >
                        −
                    </button>


                    <span>{item.quantity}</span>


                    <button
                        type="button"
                        aria-label={`Increase ${item.name} quantity`}
                        disabled={item.quantity >= 100}
                        onClick={() =>
                            increaseQuantity(item.id)
                        }
                    >
                        +
                    </button>

                </div>

            </div>


            <div className="cart-item-end">

                <strong>
                    KSh {itemTotal.toFixed(2)}
                </strong>


                <button
                    className="remove-link"
                    onClick={() =>
                        removeFromCart(item.id)
                    }
                >

                    Remove

                </button>

            </div>

        </article>
    );
}

export default CartItem;