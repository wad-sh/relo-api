
def test_customer_cannot_view_another_customers_order(
    client, user_token, pending_order_local
):
    client.post(
        "/users/register",
        json={
            "username": "other_customer",
            "email": "other_customer@gmail.com",
            "phone_number": "0591111111",
            "password": "12345678"
        }
    )

    login = client.post(
        "/users/login",
        data={
            "username": "other_customer",
            "password": "12345678"
        }
    )
    other_token = login.json()["access_token"]

    response = client.get(
        f"/orders/{pending_order_local}",
        headers={"Authorization": f"Bearer {other_token}"}
    )

    assert response.status_code == 404


def test_customer_cannot_update_another_customers_order(
    client, pending_order_local
):
    client.post(
        "/users/register",
        json={
            "username": "other_customer",
            "email": "other_customer@gmail.com",
            "phone_number": "0591111111",
            "password": "12345678"
        }
    )

    login = client.post(
        "/users/login",
        data={
            "username": "other_customer",
            "password": "12345678"
        }
    )
    other_token = login.json()["access_token"]

    response = client.put(
        f"/orders/{pending_order_local}/cancel",
        headers={"Authorization": f"Bearer {other_token}"}
    )

    assert response.status_code == 404


def test_driver_cannot_update_another_drivers_trip(
    client, active_trip, token_driver_default_2
):
    response = client.put(
        f"/trips/{active_trip}/status",
        headers={
            "Authorization": f"Bearer {token_driver_default_2}"
        }
    )

    assert response.status_code == 404


def test_driver_cannot_delete_another_drivers_trip(
    client, active_trip, token_driver_default_2
):
    response = client.delete(
        f"/trips/{active_trip}",
        headers={
            "Authorization": f"Bearer {token_driver_default_2}"
        }
    )

    assert response.status_code == 404


def test_driver_cannot_view_another_drivers_trip(
    client, active_trip, token_driver_default_2
):
    response = client.get(
        "/trips/driver",
        headers={
            "Authorization": f"Bearer {token_driver_default_2}"
        }
    )

    assert response.status_code == 200
    assert all(
        trip["id"] != active_trip
        for trip in response.json()
    )
