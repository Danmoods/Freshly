from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from rest_framework.test import APITestCase

from accounts.models import Customer, AuthToken
from orders.models import Order

from .models import Feedback


class FeedbackTests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.customer = Customer.objects.create_user(
            phone_number="0790000030",
            full_name="Feedback Customer",
            password="FreshlyCustomer@2026!"
        )

        cls.other_customer = Customer.objects.create_user(
            phone_number="0790000031",
            full_name="Other Customer",
            password="FreshlyCustomer@2026!"
        )

        cls.admin = Customer.objects.create_superuser(
            phone_number="0790000032",
            full_name="Administrator",
            password="FreshlyAdmin@2026!"
        )

        cls.order = Order.objects.create(
            customer=cls.customer,
            event_date=timezone.localdate(),
            delivery_address="Nairobi",
            total_amount=Decimal("3000.00"),
            status=Order.Status.DELIVERED
        )

        cls.pending_order = Order.objects.create(
            customer=cls.customer,
            event_date=timezone.localdate() + timedelta(days=3),
            delivery_address="Nairobi",
            total_amount=Decimal("1800.00")
        )

    def setUp(self):

        self.url = "/feedback/"

        self.data = {
            "order_id": self.order.id,
            "rating": 5,
            "comment": "Excellent juice!"
        }

        self.authenticate_as(self.customer)

    def authenticate_as(self, customer):

        token, _ = AuthToken.issue(customer)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

    # Test 1: Successful feedback

    def test_create_feedback(self):

        response = self.client.post(
            self.url,
            self.data,
            format="json"
        )

        self.assertEqual(
            response.status_code, 201,
            response.data
        )

        self.assertEqual(
            Feedback.objects.count(), 1
        )

        self.assertEqual(
            Feedback.objects.first().rating, 5
        )

    # Test 2: Invalid ratings

    def test_invalid_rating(self):

        for rating in [0, -1, 6, 10]:

            with self.subTest(rating=rating):

                self.data["rating"] = rating

                response = self.client.post(
                    self.url,
                    self.data,
                    format="json"
                )

                self.assertEqual(
                    response.status_code, 400
                )

        self.assertEqual(Feedback.objects.count(), 0)

    # Test 3: Pending order cannot be reviewed

    def test_pending_order_feedback(self):

        self.data["order_id"] = self.pending_order.id

        response = self.client.post(
            self.url,
            self.data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

    # Test 4: Another customer's order

    def test_feedback_ownership(self):

        self.authenticate_as(self.other_customer)

        response = self.client.post(
            self.url,
            self.data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.assertEqual(Feedback.objects.count(), 0)

    # Test 5: Duplicate feedback

    def test_duplicate_feedback(self):

        response = self.client.post(
            self.url,
            self.data,
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        response = self.client.post(
            self.url,
            self.data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.assertEqual(Feedback.objects.count(), 1)

    # Test 6: Anonymous access

    def test_anonymous_feedback(self):

        self.client.credentials()

        response = self.client.post(
            self.url,
            self.data,
            format="json"
        )

        self.assertEqual(response.status_code, 401)

    # Test 7: Customer feedback history

    def test_customer_feedback_history(self):

        Feedback.objects.create(
            order=self.order,
            rating=5
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)

        self.authenticate_as(self.other_customer)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 0)

    # Test 8: Administrator statistics

    def test_admin_feedback_statistics(self):

        Feedback.objects.create(
            order=self.order,
            rating=5
        )

        self.authenticate_as(self.admin)

        response = self.client.get(
            "/admin/feedback/stats"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["total_reviews"], 1
        )

        self.assertEqual(
            response.data["average_rating"], 5.0
        )

        self.assertEqual(
            response.data["positive_feedback_percentage"],
            100.0
        )

        self.assertEqual(
            response.data["rating_distribution"]["5"],
            1
        )
    # Test 9: Administrator access protection

    def test_admin_feedback_permissions(self):

        urls = [
            "/admin/feedback",
            "/admin/feedback/stats"
        ]

        for url in urls:

            response = self.client.get(url)

            self.assertEqual(response.status_code, 403)

        self.client.credentials()

        for url in urls:

            response = self.client.get(url)

            self.assertEqual(response.status_code, 401)

    # Test 10: Order feedback indicator

    def test_order_feedback_indicator(self):

        url = f"/orders/{self.order.id}"

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            response.data["has_feedback"]
        )

        Feedback.objects.create(
            order=self.order,
            rating=5
        )

        response = self.client.get(url)

        self.assertTrue(
            response.data["has_feedback"]
        )

    def test_admin_feedback_list(self):

        Feedback.objects.create(
            order=self.order,
            rating=5
        )

        self.authenticate_as(self.admin)

        response = self.client.get(
            "/admin/feedback"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["customer"]["id"],
            self.customer.id
        )

        self.assertNotIn(
            "password",
            response.data[0]["customer"]
        )


    def test_empty_feedback_statistics(self):

        self.authenticate_as(self.admin)

        response = self.client.get(
            "/admin/feedback/stats"
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["total_reviews"], 0
        )

        self.assertIsNone(
            response.data["average_rating"]
        )

        self.assertIsNone(
            response.data["positive_feedback_percentage"]
        )

        self.assertEqual(
            response.data["rating_distribution"],
            {
                "1": 0,
                "2": 0,
                "3": 0,
                "4": 0,
                "5": 0
            }
        )