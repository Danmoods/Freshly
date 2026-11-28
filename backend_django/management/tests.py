from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from rest_framework.test import APITestCase

from accounts.models import Customer, AuthToken
from products.models import Product
from orders.models import Order


class AdminManagementTests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.admin = Customer.objects.create_superuser(
            phone_number="0790000020",
            full_name="Test Administrator",
            password="FreshlyAdmin@2026!"
        )

        cls.customer = Customer.objects.create_user(
            phone_number="0790000021",
            full_name="Test Customer",
            password="FreshlyCustomer@2026!"
        )

        cls.product = Product.objects.create(
            name="Mango Juice",
            category="Juice",
            price=Decimal("180.00")
        )

        cls.pending_order = Order.objects.create(
            customer=cls.customer,
            event_date=timezone.localdate() + timedelta(days=3),
            delivery_address="Strathmore University",
            total_amount=Decimal("3000.00"),
            status=Order.Status.PENDING
        )

        cls.delivered_order = Order.objects.create(
            customer=cls.customer,
            event_date=timezone.localdate(),
            delivery_address="Nairobi CBD",
            total_amount=Decimal("5000.00"),
            status=Order.Status.DELIVERED
        )


    def authenticate_as(self, customer):

        token, _ = AuthToken.issue(customer)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )


    # Test 1: Dashboard calculations

    def test_dashboard_statistics(self):

        self.authenticate_as(self.admin)

        response = self.client.get("/admin/dashboard")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["total_customers"], 1
        )

        self.assertEqual(
            response.data["total_products"], 1
        )

        self.assertEqual(
            response.data["available_products"], 1
        )

        self.assertEqual(
            response.data["total_orders"], 2
        )

        self.assertEqual(
            response.data["pending_orders"], 1
        )

        self.assertEqual(
            response.data["delivered_orders"], 1
        )

        self.assertEqual(
            response.data["delivered_order_value"],
            "5000.00"
        )


    # Test 2: Anonymous access restrictions

    def test_anonymous_access_denied(self):

        for url in [
            "/admin/dashboard",
            "/admin/orders",
            f"/admin/orders/{self.pending_order.id}"
        ]:

            with self.subTest(url=url):

                response = self.client.get(url)

                self.assertEqual(
                    response.status_code, 401
                )


    # Test 3: Customer access restrictions

    def test_customer_access_denied(self):

        self.authenticate_as(self.customer)

        for url in [
            "/admin/dashboard",
            "/admin/orders",
            f"/admin/orders/{self.pending_order.id}"
        ]:

            with self.subTest(url=url):

                response = self.client.get(url)

                self.assertEqual(
                    response.status_code, 403
                )


    # Test 4: Retrieve all orders and customer information

    def test_admin_order_list(self):

        self.authenticate_as(self.admin)

        response = self.client.get("/admin/orders")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 2)

        self.assertEqual(
            response.data[0]["customer"]["id"],
            self.customer.id
        )

        self.assertNotIn(
            "password",
            response.data[0]["customer"]
        )

        response = self.client.get(
            f"/admin/orders/{self.pending_order.id}"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["id"],
            self.pending_order.id
        )


    # Test 5: Order filtering and searching

    def test_order_filtering(self):

        self.authenticate_as(self.admin)

        response = self.client.get(
            "/admin/orders?status=pending"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["status"],
            "pending"
        )

        response = self.client.get(
            "/admin/orders?search=Strathmore"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["id"],
            self.pending_order.id
        )

        response = self.client.get(
            "/admin/orders?status=unknown"
        )

        self.assertEqual(response.status_code, 400)


    # Test 6: Dashboard without delivered orders

    def test_zero_delivered_order_value(self):

        self.authenticate_as(self.admin)

        self.delivered_order.status = Order.Status.CANCELLED

        self.delivered_order.save(
            update_fields=["status"]
        )

        response = self.client.get("/admin/dashboard")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["delivered_order_value"],
            "0.00"
        )

    def test_complete_order_lifecycle(self):

        self.authenticate_as(self.admin)

        url = (
            f"/admin/orders/"
            f"{self.pending_order.id}/status"
        )

        for new_status in [
            "confirmed",
            "preparing",
            "out_for_delivery",
            "delivered"
        ]:

            with self.subTest(status=new_status):

                response = self.client.patch(
                    url,
                    {"status": new_status},
                    format="json"
                )

                self.assertEqual(
                    response.status_code, 200
                )

                self.pending_order.refresh_from_db()

                self.assertEqual(
                    self.pending_order.status,
                    new_status
                )


    def test_invalid_status_transition(self):

        self.authenticate_as(self.admin)

        response = self.client.patch(
            f"/admin/orders/{self.pending_order.id}/status",
            {"status": "delivered"},
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.pending_order.refresh_from_db()

        self.assertEqual(
            self.pending_order.status,
            Order.Status.PENDING
        )


    def test_delivered_order_cannot_be_reopened(self):

        self.authenticate_as(self.admin)

        response = self.client.patch(
            f"/admin/orders/{self.delivered_order.id}/status",
            {"status": "pending"},
            format="json"
        )

        self.assertEqual(response.status_code, 400)


    def test_unknown_order_status(self):

        self.authenticate_as(self.admin)

        response = self.client.patch(
            f"/admin/orders/{self.pending_order.id}/status",
            {"status": "finished"},
            format="json"
        )

        self.assertEqual(response.status_code, 400)


    def test_customer_cannot_update_order_status(self):

        self.authenticate_as(self.customer)

        response = self.client.patch(
            f"/admin/orders/{self.pending_order.id}/status",
            {"status": "confirmed"},
            format="json"
        )

        self.assertEqual(response.status_code, 403)

        self.pending_order.refresh_from_db()

        self.assertEqual(
            self.pending_order.status,
            Order.Status.PENDING
        )


    def test_admin_customer_directory(self):

        self.authenticate_as(self.admin)

        response = self.client.get(
            "/admin/customers"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["id"],
            self.customer.id
        )

        self.assertNotIn(
            "password",
            response.data[0]
        )

        response = self.client.get(
            "/admin/customers?search=Test"
        )

        self.assertEqual(len(response.data), 1)

        response = self.client.get(
            f"/admin/customers/{self.customer.id}"
        )

        self.assertEqual(response.status_code, 200)


    def test_admin_delivery_schedule(self):

        self.authenticate_as(self.admin)

        response = self.client.get(
            "/admin/deliveries"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["id"],
            self.pending_order.id
        )

        response = self.client.get(
            "/admin/deliveries?date="
            + str(self.pending_order.event_date)
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)

        response = self.client.get(
            "/admin/deliveries?date=invalid"
        )

        self.assertEqual(response.status_code, 400)


    def test_management_access_restrictions(self):

        urls = [
            "/admin/customers",
            f"/admin/customers/{self.customer.id}",
            "/admin/deliveries"
        ]

        self.client.credentials()

        for url in urls:

            response = self.client.get(url)

            self.assertEqual(response.status_code, 401)

        response = self.client.patch(
            f"/admin/orders/{self.pending_order.id}/status",
            {"status": "confirmed"},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

        self.authenticate_as(self.customer)

        for url in urls:

            response = self.client.get(url)

            self.assertEqual(response.status_code, 403)