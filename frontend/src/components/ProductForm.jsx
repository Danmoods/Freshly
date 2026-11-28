import { useState } from "react";
import { X } from "lucide-react";

function ProductForm({
    product,
    onSave,
    onClose,
    saving,
    error
}) {

    const isEditing = Boolean(product);

    const [validationError, setValidationError] = useState("");

    const [formData, setFormData] = useState({
        name: product?.name || "",
        category: product?.category || "Juice",
        price: product?.price || "",
        size: product?.size || "",
        description: product?.description || "",
        image_url: product?.image_url || "",
        is_available: product?.is_available ?? true
    });


    function handleChange(event) {

        const { name, value, type, checked } = event.target;

        setFormData(previous => ({
            ...previous,
            [name]: type === "checkbox" ? checked : value
        }));
    }


    function handleSubmit(event) {

        event.preventDefault();
        setValidationError("");

        if (saving) {
            return;
        }

        if (!formData.name.trim() || !formData.category.trim()) {

            setValidationError(
                "Product name and category are required."
            );

            return;
        }

        const price = Number(formData.price);

        if (!Number.isFinite(price) || price <= 0) {

            setValidationError(
                "Price must be a positive number."
            );

            return;
        }

        const imageUrl = formData.image_url.trim();

        if (imageUrl) {

            let validImageUrl = false;

            if (imageUrl.startsWith("/images/")) {
                validImageUrl = true;
            } else {

                try {
                    validImageUrl =
                        new URL(imageUrl).protocol === "https:";
                } catch {
                    validImageUrl = false;
                }
            }

            if (!validImageUrl) {

                setValidationError(
                    "Use an HTTPS image URL or a local /images/ path."
                );

                return;
            }
        }

        const productData = {
            name: formData.name.trim(),
            category: formData.category.trim(),
            price: formData.price,
            size: formData.size.trim() || null,
            description: formData.description.trim() || null,
            image_url: imageUrl || null
        };

        if (isEditing) {
            productData.is_available = formData.is_available;
        }

        onSave(productData);
    }


    return (

        <section className="admin-panel product-editor">

            <div className="admin-panel-heading">

                <div>

                    <p className="eyebrow">
                        YOUR FRESH MENU
                    </p>

                    <h2>
                        {isEditing
                            ? "Edit product."
                            : "Add a new product."}
                    </h2>

                </div>

                <button
                    type="button"
                    className="icon-button"
                    aria-label="Close product form"
                    disabled={saving}
                    onClick={onClose}
                >
                    <X size={20} />
                </button>

            </div>


            <form onSubmit={handleSubmit}>

                <fieldset
                    className="product-editor-fields"
                    disabled={saving}
                >

                    <div className="form-grid">

                        <label className="full">

                            Product name

                            <input
                                type="text"
                                name="name"
                                value={formData.name}
                                onChange={handleChange}
                                placeholder="Mango Juice"
                                maxLength={100}
                                required
                            />

                        </label>


                        <label>

                            Category

                            <input
                                name="category"
                                list="product-categories"
                                value={formData.category}
                                onChange={handleChange}
                                required
                            />

                            <datalist id="product-categories">

                                <option value="Juice" />
                                <option value="Fruit" />
                                <option value="Combo" />

                            </datalist>

                        </label>


                        <label>

                            Size

                            <input
                                type="text"
                                name="size"
                                placeholder="500ml"
                                value={formData.size}
                                onChange={handleChange}
                            />

                        </label>


                        <label className="full">

                            Price (KSh)

                            <input
                                type="number"
                                name="price"
                                min="0.01"
                                step="0.01"
                                value={formData.price}
                                onChange={handleChange}
                                placeholder="180.00"
                                required
                            />

                        </label>


                        <label className="full">

                            Product description

                            <textarea
                                name="description"
                                rows={4}
                                value={formData.description}
                                onChange={handleChange}
                                placeholder="Freshly squeezed tropical mango juice..."
                            />

                        </label>


                        <label className="full">

                            Product image URL

                            <input
                                type="text"
                                name="image_url"
                                value={formData.image_url}
                                onChange={handleChange}
                                placeholder="https://... or /images/mango.jpg"
                            />

                        </label>

                    </div>


                    {isEditing ? (

                        <label className="product-availability">

                            <input
                                type="checkbox"
                                name="is_available"
                                checked={formData.is_available}
                                onChange={handleChange}
                            />

                            Available for ordering

                        </label>

                    ) : (

                        <p className="product-editor-note">

                            New products will be available
                            for ordering by default.

                        </p>

                    )}

                </fieldset>


                {(validationError || error) && (

                    <p className="dashboard-error" role="alert">

                        {validationError || error}

                    </p>

                )}


                <div className="product-form-actions">

                    <button
                        type="button"
                        className="button order-outline"
                        disabled={saving}
                        onClick={onClose}
                    >
                        Cancel
                    </button>

                    <button
                        type="submit"
                        className="button button-dark"
                        disabled={saving}
                    >

                        {saving
                            ? "Saving..."
                            : isEditing
                                ? "Save changes"
                                : "Create product"}

                        <span>→</span>

                    </button>

                </div>

            </form>

        </section>
    );
}

export default ProductForm;