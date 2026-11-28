import { useEffect, useState } from "react";

import { getProducts } from "../services/productService";

import ProductCard from "./ProductCard";

import CategoryFilter from "./CategoryFilter";


function ProductCatalogue({ onAddToCart }) {

    const [products, setProducts] = useState([]);

    const [selectedCategory, setSelectedCategory] =
        useState("all");

    const [loading, setLoading] = useState(true);

    const [error, setError] = useState(null);


    useEffect(() => {

        let active = true;

        async function loadProducts() {

            try {

                const data = await getProducts();

                if (active) {
                    setProducts(data);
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

        loadProducts();

        return () => {
            active = false;
        };

    }, []);


    const filteredProducts = products.filter(product => {

        const category = product.category
            .trim()
            .toLowerCase();

        if (selectedCategory === "all") {
            return true;
        }

        if (selectedCategory === "fruit") {
            return ["fruit", "fruits", "fruit box", "fruit boxes"]
                .includes(category);
        }

        if (selectedCategory === "juice") {
            return ["juice", "juices", "fresh juice"]
                .includes(category);
        }

        if (selectedCategory === "combo") {
            return ["combo", "combos"].includes(category);
        }

        return false;

    });


    return (

        <section className="section shop-section" id="shop">

            <div className="section-heading">

                <div>

                    <p className="eyebrow">
                        THE FRESH LIST
                    </p>

                    <h2>
                        A good place<br />
                        to <em>start.</em>
                    </h2>

                </div>

                <p className="section-intro">
                    A small menu with good things in it.
                    Choose your favourites and pre-order
                    fresh products for your next event.
                </p>

            </div>


            <div className="shop-controls">

                <CategoryFilter
                    selectedCategory={selectedCategory}
                    onCategoryChange={setSelectedCategory}
                />

                <span className="menu-count">

                    {filteredProducts.length} menu items

                </span>

            </div>


            <div className="product-grid" aria-live="polite">

                {loading ? (

                    <p className="empty-state">
                        Loading fresh products...
                    </p>

                ) : error ? (

                    <p className="empty-state">
                        Unable to load products: {error}
                    </p>

                ) : filteredProducts.length === 0 ? (

                    <p className="empty-state">
                        No products found in this category.
                    </p>

                ) : (

                    filteredProducts.map(product => (

                        <ProductCard
                            key={product.id}
                            product={product}
                            onAddToCart={onAddToCart}
                        />

                    ))

                )}

            </div>

        </section>
    );
}

export default ProductCatalogue;