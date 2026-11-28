import { useState, useEffect, useRef } from "react";

import {
    Plus,
    Pencil,
    Archive,
    RotateCcw
} from "lucide-react";

import { useAuth } from "../../context/useAuth";

import {
    getProducts,
    createProduct,
    updateProduct,
    archiveProduct
} from "../../services/productService";

import { formatCurrency } from "../../utils/orderUtils";

import ProductForm from "../../components/ProductForm";


const categories = [
    { id: "all", label: "Everything" },
    { id: "juice", label: "Fresh juice" },
    { id: "fruit", label: "Fruit boxes" },
    { id: "combo", label: "Combos" }
];


function ProductPhoto({ product }) {

    const [failed, setFailed] = useState(false);

    if (!product.image_url || failed) {

        return (

            <div className="admin-product-placeholder">
                <span>✳</span>
                <small>FRESHLY</small>
            </div>

        );
    }

    return (

        <img
            src={product.image_url}
            alt={product.name}
            loading="lazy"
            onError={() => setFailed(true)}
        />

    );
}


function AdminProducts({ refreshKey, onChanged }) {

    const { token } = useAuth();

    const [products, setProducts] = useState([]);

    const [loading, setLoading] = useState(true);

    const [loadError, setLoadError] = useState("");

    const [error, setError] = useState("");

    const [success, setSuccess] = useState("");

    const [search, setSearch] = useState("");

    const [category, setCategory] = useState("all");

    const [availability, setAvailability] = useState("all");

    const [editor, setEditor] = useState(null);

    const [busy, setBusy] = useState(false);

    const mutationLock = useRef(false);


    // Retrieve products

    useEffect(() => {

        let active = true;

        async function loadProducts() {

            setLoading(true);
            setLoadError("");

            try {

                const data = await getProducts();

                if (active) {
                    setProducts(data);
                }

            } catch (error) {

                if (active) {
                    setLoadError(error.message);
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

    }, [refreshKey]);


    // Open creation form

    function openCreateForm() {

        setError("");
        setSuccess("");

        setEditor({
            product: null
        });
    }


    // Open editing form

    function openEditForm(product) {

        setError("");
        setSuccess("");

        setEditor({
            product
        });
    }


    function closeForm() {

        if (!busy) {

            setEditor(null);
            setError("");
        }
    }


    // Create or update product

    async function handleSave(productData) {

        if (mutationLock.current || !editor) {
            return;
        }

        mutationLock.current = true;
        setBusy(true);

        setError("");
        setSuccess("");

        try {

            if (editor.product) {

                await updateProduct(
                    editor.product.id,
                    productData,
                    token
                );

                setSuccess(
                    "Product updated successfully."
                );

            } else {

                await createProduct(
                    productData,
                    token
                );

                setSuccess(
                    "New product added successfully."
                );
            }

            setEditor(null);

            onChanged();

        } catch (error) {

            setError(error.message);

        } finally {

            mutationLock.current = false;
            setBusy(false);
        }
    }


    // Archive or restore product

    async function handleAvailability(product) {

        if (mutationLock.current) {
            return;
        }

        const action = product.is_available
            ? "archive"
            : "restore";

        const confirmed = window.confirm(
            `Are you sure you want to ${action} ${product.name}?`
        );

        if (!confirmed) {
            return;
        }

        mutationLock.current = true;
        setBusy(true);

        setError("");
        setSuccess("");

        try {

            if (product.is_available) {

                await archiveProduct(
                    product.id,
                    token
                );

                setSuccess(
                    `${product.name} has been archived.`
                );

            } else {

                await updateProduct(
                    product.id,
                    { is_available: true },
                    token
                );

                setSuccess(
                    `${product.name} is available again.`
                );
            }

            onChanged();

        } catch (error) {

            setError(error.message);

        } finally {

            mutationLock.current = false;
            setBusy(false);
        }
    }


    // Filter products

    const filteredProducts = products.filter(product => {

        const productCategory =
            product.category.trim().toLowerCase();

        const searchTerm = search.trim().toLowerCase();

        const matchesSearch =

            product.name.toLowerCase().includes(searchTerm) ||

            productCategory.includes(searchTerm) ||

            (product.description || "")
                .toLowerCase()
                .includes(searchTerm);


        const categoryAliases = {

            juice: ["juice", "juices", "fresh juice"],

            fruit: ["fruit", "fruits", "fruit box", "fruit boxes"],

            combo: ["combo", "combos"]
        };


        const matchesCategory =

            category === "all" ||

            (categoryAliases[category] || [])
                .includes(productCategory);


        const matchesAvailability =

            availability === "all" ||

            (availability === "available" && product.is_available) ||

            (availability === "unavailable" && !product.is_available);


        return (
            matchesSearch &&
            matchesCategory &&
            matchesAvailability
        );
    });


    const availableCount = products.filter(
        product => product.is_available
    ).length;


    return (

        <div className="admin-products">

            <section className="admin-panel">

                <div className="admin-panel-heading">

                    <div>

                        <p className="eyebrow">
                            INVENTORY MANAGEMENT
                        </p>

                        <h2>
                            Your fresh <em>menu.</em>
                        </h2>

                        <p className="admin-product-count">

                            {products.length} products ·{" "}
                            {availableCount} available

                        </p>

                    </div>


                    <button
                        className="button button-dark"
                        disabled={busy || editor !== null}
                        onClick={openCreateForm}
                    >

                        <Plus size={18} />

                        Add product

                    </button>

                </div>


                <div className="admin-toolbar">

                    <input
                        type="search"
                        aria-label="Search products"
                        placeholder="Search your products..."
                        value={search}
                        onChange={event =>
                            setSearch(event.target.value)
                        }
                    />


                    <select
                        aria-label="Filter by availability"
                        value={availability}
                        onChange={event =>
                            setAvailability(event.target.value)
                        }
                    >

                        <option value="all">
                            All availability
                        </option>

                        <option value="available">
                            Available
                        </option>

                        <option value="unavailable">
                            Unavailable
                        </option>

                    </select>

                </div>


                <div
                    className="category-tabs admin-product-filters"
                    role="group"
                    aria-label="Product categories"
                >

                    {categories.map(item => (

                        <button
                            key={item.id}
                            className={`filter-btn ${
                                category === item.id
                                    ? "active"
                                    : ""
                            }`}
                            aria-pressed={category === item.id}
                            onClick={() => setCategory(item.id)}
                        >

                            {item.label}

                        </button>

                    ))}

                </div>


                {success && (

                    <p className="dashboard-success" role="status">
                        {success}
                    </p>

                )}


                {!editor && error && (

                    <p className="dashboard-error" role="alert">
                        {error}
                    </p>

                )}


                {editor && (

                    <ProductForm
                        key={editor.product?.id ?? "new"}
                        product={editor.product}
                        onSave={handleSave}
                        onClose={closeForm}
                        saving={busy}
                        error={error}
                    />

                )}


                {loading ? (

                    <p className="empty-state">
                        Loading your fresh menu...
                    </p>

                ) : loadError ? (

                    <p className="dashboard-error" role="alert">
                        {loadError}
                    </p>

                ) : filteredProducts.length === 0 ? (

                    <p className="empty-state">
                        No matching products found.
                    </p>

                ) : (

                    <div className="admin-product-grid">

                        {filteredProducts.map(product => (

                            <article
                                className="admin-product-card"
                                key={product.id}
                            >

                                <div className="admin-product-image">

                                    <ProductPhoto
                                        key={product.image_url || "empty"}
                                        product={product}
                                    />

                                    <span className="product-badge">

                                        {product.category}

                                    </span>

                                </div>


                                <div className="admin-product-info">

                                    <div className="admin-product-title">

                                        <h3>{product.name}</h3>

                                        <strong>

                                            {formatCurrency(product.price)}

                                        </strong>

                                    </div>


                                    <p>{product.description}</p>

                                    <small>
                                        {product.size || "Size not specified"}
                                    </small>


                                    <span
                                        className={`order-status ${
                                            product.is_available
                                                ? "status-delivered"
                                                : "status-cancelled"
                                        }`}
                                    >

                                        <span className="status-dot" />

                                        {product.is_available
                                            ? "Available"
                                            : "Unavailable"}

                                    </span>


                                    <div className="admin-product-actions">

                                        <button
                                            className="button order-outline"
                                            disabled={busy || editor !== null}
                                            onClick={() =>
                                                openEditForm(product)
                                            }
                                        >

                                            <Pencil size={14} />

                                            Edit

                                        </button>


                                        <button
                                            className={
                                                product.is_available
                                                    ? "cancel-order-button"
                                                    : "button button-dark"
                                            }
                                            disabled={busy || editor !== null}
                                            onClick={() =>
                                                handleAvailability(product)
                                            }
                                        >

                                            {product.is_available ? (

                                                <>
                                                    <Archive size={14} />
                                                    Archive
                                                </>

                                            ) : (

                                                <>
                                                    <RotateCcw size={14} />
                                                    Restore
                                                </>

                                            )}

                                        </button>

                                    </div>

                                </div>

                            </article>

                        ))}

                    </div>

                )}

            </section>

        </div>
    );
}

export default AdminProducts;