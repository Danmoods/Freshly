from rest_framework.test import APITestCase

from .models import Customer

from datetime import timedelta
from django.utils import timezone
from .models import AuthToken, hash_token


class CustomerRegistrationTests(APITestCase):

    def setUp(self):

        self.url = "/customers/register"

        self.registration_data = {
            "full_name": "Test Customer",
            "phone_number": "0790000001",
            "password": "FreshlyTest@2026!"
        }


    def test_customer_registration(self):

        response = self.client.post(
            self.url,
            self.registration_data,
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        self.assertEqual(Customer.objects.count(), 1)


    def test_phone_number_normalisation(self):

        self.client.post(
            self.url,
            self.registration_data,
            format="json"
        )

        customer = Customer.objects.first()

        self.assertEqual(
            customer.phone_number,
            "+254790000001"
        )


    def test_password_is_hashed(self):

        response = self.client.post(
            self.url,
            self.registration_data,
            format="json"
        )

        customer = Customer.objects.first()

        self.assertNotEqual(
            customer.password,
            self.registration_data["password"]
        )

        self.assertTrue(
            customer.check_password(
                self.registration_data["password"]
            )
        )

        self.assertNotIn(
            "password",
            response.data["customer"]
        )


    def test_duplicate_phone_number(self):

        self.client.post(
            self.url,
            self.registration_data,
            format="json"
        )

        duplicate_data = {
            **self.registration_data,
            "phone_number": "+254790000001"
        }

        response = self.client.post(
            self.url,
            duplicate_data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.assertEqual(Customer.objects.count(), 1)


    def test_invalid_phone_number(self):

        self.registration_data["phone_number"] = "12345"

        response = self.client.post(
            self.url,
            self.registration_data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)


    def test_weak_password(self):

        self.registration_data["password"] = "123456789012"

        response = self.client.post(
            self.url,
            self.registration_data,
            format="json"
        )

        self.assertEqual(response.status_code, 400)


    def test_cannot_register_as_admin(self):

        self.registration_data["is_staff"] = True

        self.registration_data["is_superuser"] = True

        self.registration_data["role"] = "admin"

        response = self.client.post(
            self.url,
            self.registration_data,
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        customer = Customer.objects.first()

        self.assertFalse(customer.is_staff)

        self.assertFalse(customer.is_superuser)

        self.assertEqual(customer.role, "customer")


class AuthenticationTests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        cls.customer = Customer.objects.create_user(
            phone_number="0790000002",
            full_name="Authentication Test Customer",
            password="FreshlySecure@2026!"
        )

        cls.admin = Customer.objects.create_superuser(
            phone_number="0790000003",
            full_name="Authentication Test Admin",
            password="FreshlyAdmin@2026!"
        )

    def login_customer(self):

        response = self.client.post(
            "/auth/login",
            {
                "phone_number": "0790000002",
                "password": "FreshlySecure@2026!"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        token = response.data["token"]

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        return token

    # Test 1: Successful login

    def test_successful_login(self):

        token = self.login_customer()

        stored_token = AuthToken.objects.get(
            token_hash=hash_token(token)
        )

        self.assertNotEqual(stored_token.token_hash, token)

        self.assertTrue(stored_token.is_valid)

    # Test 2: Incorrect password

    def test_wrong_password(self):

        response = self.client.post(
            "/auth/login",
            {
                "phone_number": "0790000002",
                "password": "IncorrectPassword"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 401)

        self.assertEqual(AuthToken.objects.count(), 0)

    # Test 3: Retrieve authenticated customer

    def test_authenticated_customer(self):

        self.login_customer()

        response = self.client.get("/auth/me")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["customer"]["id"],
            self.customer.id
        )

    # Test 4: Missing token

    def test_missing_token(self):

        response = self.client.get("/auth/me")

        self.assertEqual(response.status_code, 401)

    # Test 5: Logout and token revocation

    def test_logout_revokes_token(self):

        self.login_customer()

        response = self.client.post("/auth/logout")

        self.assertEqual(response.status_code, 200)

        response = self.client.get("/auth/me")

        self.assertEqual(response.status_code, 401)

    # Test 6: Expired token

    def test_expired_token(self):

        token = self.login_customer()

        AuthToken.objects.filter(
            token_hash=hash_token(token)
        ).update(
            expires_at=timezone.now() - timedelta(seconds=1)
        )

        response = self.client.get("/auth/me")

        self.assertEqual(response.status_code, 401)

    # Test 7: Inactive customer

    def test_inactive_customer(self):

        self.login_customer()

        self.customer.is_active = False

        self.customer.save(update_fields=["is_active"])

        response = self.client.get("/auth/me")

        self.assertEqual(response.status_code, 401)

    # Test 8: Administrator creates products

    def test_admin_bearer_permissions(self):

        token, _ = AuthToken.issue(self.admin)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.post(
            "/products/",
            {
                "name": "Pineapple Juice",
                "category": "Juice",
                "price": "180.00"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 201)

    # Test 9: Customer cannot create products

    def test_customer_bearer_permissions(self):

        self.login_customer()

        response = self.client.post(
            "/products/",
            {
                "name": "Pineapple Juice",
                "category": "Juice",
                "price": "180.00"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 403)

    # Test 10: Invalid token

    def test_invalid_token(self):

        self.client.credentials(
            HTTP_AUTHORIZATION="Bearer invalid-token"
        )

        response = self.client.get("/auth/me")

        self.assertEqual(response.status_code, 401)