from app import app
from models import db, Product
from decimal import Decimal


products = [
    {
        "name": "Mango Juice",
        "description": "Freshly squeezed tropical mango juice.",
        "category": "Juice",
        "price": "180.00",
        "size": "500ml"
    },
    {
        "name": "Orange Juice",
        "description": "Refreshing freshly squeezed oranges.",
        "category": "Juice",
        "price": "150.00",
        "size": "500ml"
    },
    {
        "name": "Passion Juice",
        "description": "Sweet and tangy passion fruit juice.",
        "category": "Juice",
        "price": "200.00",
        "size": "500ml"
    },
    {
        "name": "Pineapple Juice",
        "description": "Fresh tropical pineapple juice.",
        "category": "Juice",
        "price": "150.00",
        "size": "500ml"
    },
    {
        "name": "Seasonal Fruit Box",
        "description": "A colourful selection of seasonal fruits.",
        "category": "Fruit",
        "price": "350.00",
        "size": "Medium"
    },
    {
        "name": "Tropical Fruit Box",
        "description": "A generous selection of tropical fruits.",
        "category": "Fruit",
        "price": "500.00",
        "size": "Large"
    },
    {
        "name": "The Fresh Pair",
        "description": "A delicious combination of fresh fruit and juice.",
        "category": "Combo",
        "price": "450.00",
        "size": "Regular"
    },
    {
        "name": "Tropical Combo",
        "description": "Tropical fruits paired with refreshing juice.",
        "category": "Combo",
        "price": "650.00",
        "size": "Large"
    }
]


def seed_products():

    with app.app_context():

        for data in products:

            existing_product = Product.query.filter_by(
                name=data["name"],
                size=data["size"]
            ).first()

            if existing_product:

                print(f"Skipped: {data['name']} already exists")

                continue

            product = Product(
                name=data["name"],
                description=data["description"],
                category=data["category"],
                price=Decimal(data["price"]),
                size=data["size"],
                is_available=True
            )

            db.session.add(product)

            print(f"Added: {product.name}")

        db.session.commit()

        print("\nProduct seeding completed successfully!")


if __name__ == "__main__":
    seed_products()