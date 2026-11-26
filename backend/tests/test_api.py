from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

def test_home(client):

    response = client.get("/")

    assert response.status_code == 200

    assert response.get_json()["status"] == "success"


def test_customer_registration(client):

    response = client.post(
        "/customers/register",
        json={
            "full_name": "Test Customer",
            "phone_number": "0712345678",
            "password": "FreshJuice123!"
        }
    )

    assert response.status_code == 201

    customer = response.get_json()["customer"]

    assert customer["phone_number"] == "+254712345678"

    assert customer["role"] == "customer"

    assert "password_hash" not in customer


def test_duplicate_registration(client):

    customer_data = {
        "full_name": "Test Customer",
        "phone_number": "0712345678",
        "password": "FreshJuice123!"
    }

    first_response = client.post(
        "/customers/register",
        json=customer_data
    )

    assert first_response.status_code == 201

    customer_data["phone_number"] = "+254712345678"

    second_response = client.post(
        "/customers/register",
        json=customer_data
    )

    assert second_response.status_code == 409


def register_customer(client):

    response = client.post(
        "/customers/register",
        json={
            "full_name": "Test Customer",
            "phone_number": "0712345678",
            "password": "FreshJuice123!"
        }
    )

    assert response.status_code == 201


def login_user(client, phone, password):

    response = client.post(
        "/auth/login",
        json={
            "phone_number": phone,
            "password": password
        }
    )

    assert response.status_code == 200

    return response.get_json()["token"]


def auth_headers(token):

    return {
        "Authorization": f"Bearer {token}"
    }

def test_authentication(client):

    register_customer(client)

    token = login_user(
        client,
        "0712345678",
        "FreshJuice123!"
    )

    # Retrieve customer profile

    response = client.get(
        "/auth/me",
        headers=auth_headers(token)
    )

    assert response.status_code == 200

    assert response.get_json()["customer"]["role"] == "customer"

    # Logout

    response = client.post(
        "/auth/logout",
        headers=auth_headers(token)
    )

    assert response.status_code == 200

    # Attempt to reuse invalidated token

    response = client.get(
        "/auth/me",
        headers=auth_headers(token)
    )

    assert response.status_code == 401

def test_wrong_password(client):

    register_customer(client)

    response = client.post(
        "/auth/login",
        json={
            "phone_number": "0712345678",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 401


def test_admin_security(client):

    register_customer(client)

    token = login_user(
        client,
        "0712345678",
        "FreshJuice123!"
    )

    # Customer attempts to access dashboard

    response = client.get(
        "/admin/dashboard",
        headers=auth_headers(token)
    )

    assert response.status_code == 403

    # Visitor attempts to access dashboard

    response = client.get(
        "/admin/dashboard"
    )

    assert response.status_code == 401

    # Customer attempts to create product

    response = client.post(
        "/products/",
        headers=auth_headers(token),
        json={
            "name": "Mango Juice",
            "category": "Juice",
            "price": 150
        }
    )

    assert response.status_code == 403


def test_complete_order_workflow(client):

    # Login as administrator

    admin_token = login_user(
        client,
        "0700000001",
        "TestAdmin123!"
    )

    # Create product

    response = client.post(
        "/products/",
        headers=auth_headers(admin_token),
        json={
            "name": "Mango Juice",
            "category": "Juice",
            "description": "Fresh mango juice",
            "price": 150,
            "size": "500ml"
        }
    )

    assert response.status_code == 201

    product_id = response.get_json()["product"]["id"]

    # Register and login customer

    register_customer(client)

    customer_token = login_user(
        client,
        "0712345678",
        "FreshJuice123!"
    )

    # Generate valid event date

    today = datetime.now(
        ZoneInfo("Africa/Nairobi")
    ).date()

    event_date = (
        today + timedelta(days=3)
    ).isoformat()

    # Place order

    response = client.post(
        "/orders/",
        headers=auth_headers(customer_token),
        json={
            "event_date": event_date,
            "event_time": "10:00",
            "delivery_date": event_date,
            "delivery_time": "08:00",
            "delivery_address": "Nairobi, Kenya",
            "special_instructions": "Deliver chilled",
            "items": [
                {
                    "product_id": product_id,
                    "quantity": 10
                }
            ]
        }
    )

    assert response.status_code == 201

    order = response.get_json()["order"]

    order_id = order["id"]

    assert order["total_amount"] == "1500.00"

    assert order["status"] == "pending"

    # Update order statuses

    statuses = [
        "confirmed",
        "preparing",
        "out_for_delivery",
        "delivered"
    ]

    for status in statuses:

        response = client.patch(
            f"/admin/orders/{order_id}/status",
            headers=auth_headers(admin_token),
            json={
                "status": status
            }
        )

        assert response.status_code == 200

        assert response.get_json()["order"]["status"] == status

    # Submit customer feedback

    response = client.post(
        "/feedback/",
        headers=auth_headers(customer_token),
        json={
            "order_id": order_id,
            "rating": 5,
            "comment": "Excellent service"
        }
    )

    assert response.status_code == 201

    # Retrieve administrator dashboard

    response = client.get(
        "/admin/dashboard",
        headers=auth_headers(admin_token)
    )

    assert response.status_code == 200

    dashboard = response.get_json()

    assert dashboard["delivered_orders"] == 1

    assert dashboard["delivered_order_value"] == "1500.00"

    # Retrieve feedback statistics

    response = client.get(
        "/admin/feedback/stats",
        headers=auth_headers(admin_token)
    )

    assert response.status_code == 200

    assert response.get_json()["average_rating"] == 5.0