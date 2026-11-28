from rest_framework.test import APITestCase
from accounts.models import AuthToken

from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError

from accounts.models import Customer
from products.models import Product

from .models import Order, OrderItem

from datetime import time




class OrderModelTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.customer = Customer.objects.create_user(
            phone_number="0790000004",
            full_name="Order Test Customer",
            password="FreshlyOrder@2026!"
        )

        cls.product = Product.objects.create(
            name="Mango Juice",
            category="Juice",
            price=Decimal("180.00")
        )

        cls.order = Order.objects.create(
            customer=cls.customer,
            event_date=timezone.localdate() + timedelta(days=3),
            delivery_address="Nairobi",
            total_amount=Decimal("1800.00")
        )

        cls.item = OrderItem.objects.create(
            order=cls.order,
            product=cls.product,
            product_name=cls.product.name,
            quantity=10,
            unit_price=Decimal("180.00"),
            subtotal=Decimal("1800.00")
        )


    def test_default_order_status(self):

        self.assertEqual(
            self.order.status,
            Order.Status.PENDING
        )


    def test_customer_order_relationship(self):

        self.assertIn(
            self.order,
            self.customer.orders.all()
        )


    def test_order_item_relationship(self):

        self.assertEqual(
            self.order.items.count(),
            1
        )


    def test_historical_price_preservation(self):

        self.product.price = Decimal("250.00")

        self.product.save()

        self.item.refresh_from_db()

        self.assertEqual(
            self.item.unit_price,
            Decimal("180.00")
        )

        self.assertEqual(
            self.item.subtotal,
            Decimal("1800.00")
        )


    def test_order_item_database_protection(self):

        with self.assertRaises(ProtectedError):

            self.product.delete()

        with self.assertRaises(IntegrityError):

            with transaction.atomic():

                OrderItem.objects.filter(
                    pk=self.item.pk
                ).update(quantity=0)


class OrderAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.customer = Customer.objects.create_user(
            phone_number="0790000010",
            full_name="Checkout Test Customer",
            password="FreshlyCheckout@2026!"
        )

        cls.other_customer = Customer.objects.create_user(
            phone_number="0790000011",
            full_name="Another Test Customer",
            password="FreshlyCustomer@2026!"
        )

        cls.admin = Customer.objects.create_superuser(
            phone_number="0790000012",
            full_name="Test Administrator",
            password="FreshlyAdmin@2026!"
        )

        cls.mango = Product.objects.create(
            name="Mango Juice",
            category="Juice",
            price=Decimal("180.00")
        )

        cls.watermelon = Product.objects.create(
            name="Watermelon Juice",
            category="Juice",
            price=Decimal("150.00")
        )

    


    def setUp(self):

        self.url = "/orders/"

        self.order_data = {
            "event_date": str(
                timezone.localdate() + timedelta(days=2)
            ),

            "delivery_address": "Strathmore University",

            "items": [
                {
                    "product_id": self.mango.id,
                    "quantity": 10
                },
                {
                    "product_id": self.watermelon.id,
                    "quantity": 5
                }
            ]
        }

        self.authenticate_as(self.customer)


    def authenticate_as(self, customer):

        token, _ = AuthToken.issue(customer)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )


    def create_order(self):

        response = self.client.post(
            self.url,
            self.order_data,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            201,
            response.data
        )

        return Order.objects.get(
            pk=response.data["order"]["id"]
        )


    # Test 1: Successful checkout

    def test_create_order(self):

        order = self.create_order()

        self.assertEqual(
            order.customer,
            self.customer
        )

        self.assertEqual(
            order.total_amount,
            Decimal("2550.00")
        )

        self.assertEqual(order.items.count(), 2)

        self.assertEqual(
            order.status,
            Order.Status.PENDING
        )


    # Test 2: Unauthenticated checkout

    def test_unauthenticated_checkout(self):

        self.client.credentials()

        response = self.client.post(
            self.url,
            self.order_data,
            format="json"
        )

        self.assertEqual(response.status_code, 401)

        self.assertEqual(Order.objects.count(), 0)


    # Test 3: Administrator cannot use customer checkout

    def test_admin_cannot_place_customer_order(self):

        self.authenticate_as(self.admin)

        response = self.client.post(
            self.url,
            self.order_data,
            format="json"
        )

        self.assertEqual(response.status_code, 403)

        self.assertEqual(Order.objects.count(), 0)


    # Test 4: Reject orders placed too late

    def test_advance_booking_rule(self):

        for days in [-1, 0, 1]:

            with self.subTest(days=days):

                self.order_data["event_date"] = str(
                    timezone.localdate()
                    + timedelta(days=days)
                )

                response = self.client.post(
                    self.url,
                    self.order_data,
                    format="json"
                )

                self.assertEqual(
                    response.status_code, 400
                )

                self.assertIn(
                    "event_date", response.data
                )

        self.assertEqual(Order.objects.count(), 0)


    # Test 5: Reject unavailable or nonexistent products

    def test_invalid_product_availability(self):

        self.mango.is_available = False

        self.mango.save(
            update_fields=["is_available"]
        )

        response = self.client.post(
            self.url,
            self.order_data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.mango.is_available = True

        self.mango.save(
            update_fields=["is_available"]
        )

        self.order_data["items"][0]["product_id"] = 999999

        response = self.client.post(
            self.url,
            self.order_data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.assertEqual(Order.objects.count(), 0)

        self.assertEqual(OrderItem.objects.count(), 0)


    # Test 6: Reject invalid shopping carts

    def test_invalid_cart(self):

        invalid_carts = [
            [],
            [
                {
                    "product_id": self.mango.id,
                    "quantity": 0
                }
            ],
            [
                {
                    "product_id": self.mango.id,
                    "quantity": -5
                }
            ],
            [
                {
                    "product_id": self.mango.id,
                    "quantity": 1001
                }
            ],
            [
                {
                    "product_id": self.mango.id,
                    "quantity": 2
                },
                {
                    "product_id": self.mango.id,
                    "quantity": 3
                }
            ]
        ]

        for cart in invalid_carts:

            with self.subTest(cart=cart):

                self.order_data["items"] = cart

                response = self.client.post(
                    self.url,
                    self.order_data,
                    format="json"
                )

                self.assertEqual(
                    response.status_code, 400
                )

        self.assertEqual(Order.objects.count(), 0)

        self.assertEqual(OrderItem.objects.count(), 0)


    # Test 7: Customer order ownership protection

    def test_order_ownership(self):

        order = self.create_order()

        response = self.client.get(
            f"/orders/{order.id}"
        )

        self.assertEqual(response.status_code, 200)

        self.authenticate_as(self.other_customer)

        response = self.client.get(
            f"/orders/{order.id}"
        )

        self.assertEqual(response.status_code, 404)

        response = self.client.get("/orders/")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 0)

        response = self.client.patch(
            f"/orders/{order.id}/cancel",
            {},
            format="json"
        )

        self.assertEqual(response.status_code, 404)

        order.refresh_from_db()

        self.assertEqual(
            order.status,
            Order.Status.PENDING
        )


    # Test 8: Cancel a pending order

    def test_cancel_pending_order(self):

        order = self.create_order()

        response = self.client.patch(
            f"/orders/{order.id}/cancel",
            {},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        order.refresh_from_db()

        self.assertEqual(
            order.status,
            Order.Status.CANCELLED
        )

        self.assertEqual(order.items.count(), 2)


    # Test 9: Confirmed orders cannot be cancelled

    def test_cannot_cancel_confirmed_order(self):

        order = self.create_order()

        order.status = Order.Status.CONFIRMED

        order.save(update_fields=["status"])

        response = self.client.patch(
            f"/orders/{order.id}/cancel",
            {},
            format="json"
        )

        self.assertEqual(response.status_code, 409)

        order.refresh_from_db()

        self.assertEqual(
            order.status,
            Order.Status.CONFIRMED
        )




    # Test 10: Frontend price manipulation

    def test_price_manipulation(self):

        self.order_data["total_amount"] = "1.00"

        self.order_data["customer"] = self.other_customer.id

        self.order_data["status"] = "delivered"

        self.order_data["items"][0]["unit_price"] = "0.10"

        self.order_data["items"][0]["subtotal"] = "1.00"

        order = self.create_order()

        self.assertEqual(
            order.total_amount,
            Decimal("2550.00")
        )

        self.assertEqual(
            order.customer,
            self.customer
        )

        self.assertEqual(
            order.status,
            Order.Status.PENDING
        )

        mango_item = order.items.get(
            product=self.mango
        )

        self.assertEqual(
            mango_item.unit_price,
            Decimal("180.00")
        )

    def test_advanced_booking_details(self):

        self.order_data.update({
            "event_time": "10:00",
            "delivery_date": self.order_data["event_date"],
            "delivery_time": "08:30",
            "special_instructions": "Deliver to reception."
        })

        order = self.create_order()

        self.assertEqual(
            order.event_time,
            time(10, 0)
        )

        self.assertEqual(
            order.delivery_time,
            time(8, 30)
        )

        self.assertEqual(
            order.delivery_date,
            order.event_date
        )

        self.assertEqual(
            order.special_instructions,
            "Deliver to reception."
        )


    def test_delivery_after_event_date(self):

        self.order_data["delivery_date"] = str(
            timezone.localdate() + timedelta(days=3)
        )

        response = self.client.post(
            self.url,
            self.order_data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.assertIn("delivery_date", response.data)

        self.assertEqual(Order.objects.count(), 0)


    def test_delivery_after_event_time(self):

        self.order_data.update({
            "event_time": "10:00",
            "delivery_date": self.order_data["event_date"],
            "delivery_time": "14:00"
        })

        response = self.client.post(
            self.url,
            self.order_data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.assertIn("delivery_time", response.data)

        self.assertEqual(Order.objects.count(), 0)


    def test_delivery_advance_booking(self):

        self.order_data["delivery_date"] = str(
            timezone.localdate() + timedelta(days=1)
        )

        response = self.client.post(
            self.url,
            self.order_data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.assertIn("delivery_date", response.data)

        self.assertEqual(Order.objects.count(), 0)


    def test_default_delivery_date(self):

        order = self.create_order()

        self.assertEqual(
            order.delivery_date,
            order.event_date
        )

    def test_booking_info(self):

        self.client.credentials()

        response = self.client.get(
            "/orders/booking-info"
        )

        self.assertEqual(response.status_code, 200)

        today = timezone.localdate()

        self.assertEqual(
            response.data["current_date"],
            today.isoformat()
        )

        self.assertEqual(
            response.data["minimum_delivery_date"],
            (today + timedelta(days=2)).isoformat()
        )

        self.assertEqual(
            response.data["advance_booking_days"],
            2
        )

        self.assertEqual(
            response.data["timezone"],
            "Africa/Nairobi"
        )