const categories = [
    { id: "all", label: "Everything" },
    { id: "fruit", label: "Fruit boxes" },
    { id: "juice", label: "Fresh juice" },
    { id: "combo", label: "Combos" }
];


function CategoryFilter({ selectedCategory, onCategoryChange }) {

    return (

        <div
            className="category-tabs"
            role="group"
            aria-label="Filter products"
        >

            {categories.map(category => (

                <button

                    key={category.id}

                    className={`filter-btn ${
                        selectedCategory === category.id
                            ? "active"
                            : ""
                    }`}

                    aria-pressed={
                        selectedCategory === category.id
                    }

                    onClick={() =>
                        onCategoryChange(category.id)
                    }

                >

                    {category.label}

                </button>

            ))}

        </div>
    );
}

export default CategoryFilter;