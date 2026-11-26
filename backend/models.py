from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class Product(db.Model):

    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    description = db.Column(db.Text)

    category = db.Column(db.String(50), nullable=False)

    price = db.Column(db.Numeric(10, 2), nullable=False)

    size = db.Column(db.String(50))

    image_url = db.Column(db.String(500))

    is_available = db.Column(db.Boolean, default=True)

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "price": str(self.price),
            "size": self.size,
            "image_url": self.image_url,
            "is_available": self.is_available,
            "created_at": self.created_at.isoformat()
        }



class Customer(db.Model):

    __tablename__ = "customers"

    id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(
        db.String(100),
        nullable=False
    )

    phone_number = db.Column(
        db.String(20),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    is_active = db.Column(
        db.Boolean,
        default=True
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="customer",
        server_default="customer"
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(
            self.password_hash, password
        )

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "phone_number": self.phone_number,
            "is_active": self.is_active,
            "role": self.role,
            "created_at": self.created_at.isoformat()
        }


class AuthSession(db.Model):

    __tablename__ = "auth_sessions"

    id = db.Column(db.Integer, primary_key=True)

    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.id"),
        nullable=False
    )

    token_hash = db.Column(
        db.String(64),
        unique=True,
        nullable=False
    )

    expires_at = db.Column(
        db.DateTime,
        nullable=False
    )

    customer = db.relationship("Customer")


class Order(db.Model):

    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)

    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.id"),
        nullable=False
    )

    event_date = db.Column(
        db.Date,
        nullable=False
    )

    event_time = db.Column(
    db.Time,
    nullable=True
    )

    delivery_date = db.Column(
        db.Date,
        nullable=True
    )

    delivery_time = db.Column(
        db.Time,
        nullable=True
    )

    special_instructions = db.Column(
        db.Text,
        nullable=True
    )

    delivery_address = db.Column(
        db.String(250),
        nullable=False
    )

    total_amount = db.Column(
        db.Numeric(14, 2),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        default="pending",
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    customer = db.relationship("Customer")

    items = db.relationship(
        "OrderItem",
        backref="order",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "customer_id": self.customer_id,

            "event_date": self.event_date.isoformat(),

            "event_time": (
                self.event_time.isoformat()
                if self.event_time else None
            ),

            "delivery_date": (
                self.delivery_date.isoformat()
                if self.delivery_date else None
            ),

            "delivery_time": (
                self.delivery_time.isoformat()
                if self.delivery_time else None
            ),

            "delivery_address": self.delivery_address,

            "special_instructions": self.special_instructions,

            "total_amount": str(self.total_amount),

            "status": self.status,

            "created_at": self.created_at.isoformat(),

            "items": [
                item.to_dict() for item in self.items
            ]
        }


class OrderItem(db.Model):

    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)

    order_id = db.Column(
        db.Integer,
        db.ForeignKey("orders.id"),
        nullable=False
    )

    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.id"),
        nullable=False
    )

    product_name = db.Column(
        db.String(100),
        nullable=False
    )

    quantity = db.Column(
        db.Integer,
        nullable=False
    )

    unit_price = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    subtotal = db.Column(
        db.Numeric(14, 2),
        nullable=False
    )

    product = db.relationship("Product")

    def to_dict(self):
        return {
            "id": self.id,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "quantity": self.quantity,
            "unit_price": str(self.unit_price),
            "subtotal": str(self.subtotal)
        }

class Feedback(db.Model):

    __tablename__ = "feedback"

    __table_args__ = (
        db.CheckConstraint(
            "rating >= 1 AND rating <= 5",
            name="valid_feedback_rating"
        ),
    )

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    order_id = db.Column(
        db.Integer,
        db.ForeignKey("orders.id"),
        unique=True,
        nullable=False
    )

    rating = db.Column(
        db.Integer,
        nullable=False
    )

    comment = db.Column(
        db.Text,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    order = db.relationship("Order")

    def to_dict(self):

        return {
            "id": self.id,
            "order_id": self.order_id,
            "rating": self.rating,
            "comment": self.comment,
            "created_at": self.created_at.isoformat()
        }