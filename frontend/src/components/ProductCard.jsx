function ProductCard({ product, onAddToCart }) {

    const formattedPrice = new Intl.NumberFormat("en-KE", {
        style: "currency",
        currency: "KES"
    }).format(Number(product.price));

    return (

        <article className="product-card">

            <div className="product-image-wrap">

                {product.image_url ? (

                    <img
                        src={product.image_url}
                        alt={product.name}
                        loading="lazy"
                    />

                ) : (

                    <div className="product-image-placeholder">
                        <span>✳</span>
                        <p>FRESHLY</p>
                    </div>

                )}

                <span className="product-badge">
                    {product.category}
                </span>

                {!product.is_available && (

                    <div className="sold-out-overlay">
                        Out of Stock
                    </div>

                )}

            </div>

            <div className="product-info">

                <div className="product-title-row">

                    <h3>{product.name}</h3>

                    <strong>{formattedPrice}</strong>

                </div>

                <p className="product-description">
                    {product.description}
                </p>

                <p className="product-size">
                    {product.size}
                </p>

                <button
                    className="add-button"
                    disabled={!product.is_available || !onAddToCart}
                    onClick={() => onAddToCart?.(product)}
                >

                    {!product.is_available
                        ? "Unavailable"
                        : "Add to bag"}

                    <span>+</span>

                </button>

            </div>

        </article>
    );
}

export default ProductCard;