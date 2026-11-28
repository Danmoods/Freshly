from decimal import Decimal

from rest_framework.test import APITestCase

from accounts.models import Customer
from .models import Product


class ProductAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.admin = Customer.objects.create_superuser(
            phone_number="0711111111",
            full_name="Test Administrator",
            password="TestAdminPassword123!"
        )

        cls.customer = Customer.objects.create_user(
            phone_number="0722222222",
            full_name="Test Customer",
            password="TestCustomerPassword123!"
        )

        cls.product = Product.objects.create(
            name="Mango Juice",
            category="Juice",
            price=Decimal("180.00"),
            size="500ml"
        )

        cls.url = f"/products/{cls.product.id}"


    # Test 1: Retrieve all products

    def test_get_products(self):

        response = self.client.get("/products/")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(len(response.data), 1)


    # Test 2: Retrieve a single product

    def test_get_single_product(self):

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["name"],
            "Mango Juice"
        )


    # Test 3: Administrator creates a product

    def test_admin_create_product(self):

        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            "/products/",
            {
                "name": "Orange Juice",
                "category": "Juice",
                "price": "150.00"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        self.assertEqual(Product.objects.count(), 2)


    # Test 4: Administrator updates a product

    def test_admin_update_product(self):

        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            self.url,
            {"price": "200.00"},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        self.product.refresh_from_db()

        self.assertEqual(
            self.product.price,
            Decimal("200.00")
        )


    # Test 5: Archive and restore a product

    def test_admin_archive_and_restore(self):

        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 200)

        self.product.refresh_from_db()

        self.assertFalse(self.product.is_available)

        response = self.client.patch(
            self.url,
            {"is_available": True},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        self.product.refresh_from_db()

        self.assertTrue(self.product.is_available)


    # Test 6: Customer cannot modify products

    def test_customer_cannot_modify_product(self):

        self.client.force_authenticate(user=self.customer)

        response = self.client.patch(
            self.url,
            {"price": "1.00"},
            format="json"
        )

        self.assertEqual(response.status_code, 403)

        self.product.refresh_from_db()

        self.assertEqual(
            self.product.price,
            Decimal("180.00")
        )


    # Test 7: Visitors cannot create products

    def test_anonymous_cannot_create_product(self):

        response = self.client.post(
            "/products/",
            {
                "name": "Orange Juice",
                "category": "Juice",
                "price": "150.00"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 401)


    # Test 8: Reject negative prices

    def test_negative_price_is_rejected(self):

        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            self.url,
            {"price": "-100.00"},
            format="json"
        )

        self.assertEqual(response.status_code, 400)


    # Test 9: Reject invalid image URLs

    def test_invalid_image_url_is_rejected(self):

        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            self.url,
            {"image_url": "javascript:alert(1)"},
            format="json"
        )

        self.assertEqual(response.status_code, 400)