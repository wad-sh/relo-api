from app.enums.driver_modes import DrivingMode
from app.enums.route_enum import Governorate

def test_update_mode_successful (client,token_driver_default) :
    r=client.put(
        "/drivers/mode",
        headers={"Authorization" : f"Bearer {token_driver_default}"},
        json={
            "mode" :DrivingMode.LOCAL,
            "operating_area" : Governorate.NABLUS
        }
    )

    assert r.status_code == 200 
    assert r.json()["mode"] == DrivingMode.LOCAL
    assert r.json()["local_operating_area"] == Governorate.NABLUS

def test_update_mode_successful_2 (client,token_driver_default) :
    r=client.put(
        "/drivers/mode",
        headers={"Authorization" : f"Bearer {token_driver_default}"},
        json={
            "mode" :DrivingMode.TRIP,
            "operating_area" : None
        }
    )

    assert r.status_code == 200 
    assert r.json()["mode"] == DrivingMode.TRIP
    assert r.json()["local_operating_area"] == None


def test_update_mode_same_data (client,token_driver_default) :
    r=client.put(
        "/drivers/mode",
        headers={"Authorization" : f"Bearer {token_driver_default}"},
        json={
            "mode" :DrivingMode.FLEXIBLE,
            "operating_area" : Governorate.HEBRON
        }
    )

    assert r.status_code == 400 
    assert r.json()["detail"] == "your informations already like that"

def test_update_mode_area_none (client,token_driver_trip) :
    r=client.put(
        "/drivers/mode",
        headers={"Authorization" : f"Bearer {token_driver_trip}"},
        json={
            "mode" :DrivingMode.LOCAL,
            "operating_area" : None
        }
    )

    assert r.status_code == 400 
    assert r.json()["detail"] == "operating area is required for local or flexible mode"



def test_update_mode_not_driver (client,user_token) :
    r=client.put(
        "/drivers/mode",
        headers={"Authorization" : f"Bearer {user_token}"},
        json={
            "mode" :DrivingMode.LOCAL,
            "operating_area" : Governorate.NABLUS
        }
    )

    assert r.status_code == 403
    assert r.json()["detail"] == "you are not a driver"


def test_update_mode_has_trips (client,token_driver_default,active_trip) :
    r=client.put(
        "/drivers/mode",
        headers={"Authorization" : f"Bearer {token_driver_default}"},
        json={
            "mode" :DrivingMode.LOCAL,
            "operating_area" : Governorate.NABLUS
        }
    )

    assert r.status_code == 409
    assert r.json()["detail"] == "you have trips planned or active"

def test_update_mode_has_orders (client,token_driver_default,accepted_order) :
    r=client.put(
        "/drivers/mode",
        headers={"Authorization" : f"Bearer {token_driver_default}"},
        json={
            "mode" :DrivingMode.LOCAL,
            "operating_area" : Governorate.NABLUS
        }
    )

    assert r.status_code == 409
    assert r.json()["detail"] == "you have active orders as a driver"

def test_update_area_successful (client,token_driver_default) :
    r=client.put(
        "/drivers/area",
        headers={"Authorization" : f"Bearer {token_driver_default}"},
        json={
            "area" : Governorate.NABLUS
        }
    )
    assert r.status_code == 200


def test_update_area_wrong_mode (client,token_driver_trip) :
    r=client.put(
        "/drivers/area",
        headers={"Authorization" : f"Bearer {token_driver_trip}"},
        json={
            "area" : Governorate.NABLUS
        }
    )
    assert r.status_code == 400
    assert r.json()["detail"] == "mode should be local or flexible to change area"

def test_update_area_no_change (client,token_driver_default) :
    r=client.put(
        "/drivers/area",
        headers={"Authorization" : f"Bearer {token_driver_default}"},
        json={
            "area" : Governorate.HEBRON
        }
    )
    assert r.status_code == 400
    assert r.json()["detail"] == "no change"

def test_get_all_drivers_admin_success(
    client, admin_token, driver_default, driver_default_2
):
    r = client.get(
        "/drivers/admin",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert r.status_code == 200
    data = r.json()

    assert data["total"] == 2
    assert len(data["items"]) == 2
    assert data["has_next"] is False


def test_get_all_drivers_admin_forbidden(client, user_token):
    r = client.get(
        "/drivers/admin",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert r.status_code == 403


def test_get_all_drivers_admin_filter(
    client, admin_token, driver_default, driver_default_2
):
    r = client.get(
        "/drivers/admin?mode=flexible&area=Hebron",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert r.status_code == 200
    data = r.json()

    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_get_all_drivers_admin_pagination(
    client, admin_token, driver_default, driver_default_2
):
    r = client.get(
        "/drivers/admin?skip=1&limit=1",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert r.status_code == 200
    data = r.json()

    assert data["total"] == 2
    assert len(data["items"]) == 1
    assert data["skip"] == 1
    assert data["limit"] == 1
    assert data["has_next"] is False


def test_get_driver_details_admin_success(
    client, admin_token, driver_default
):
    r = client.get(
        f"/drivers/admin/{driver_default.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert r.status_code == 200
    assert r.json()["id"] == driver_default.id
    assert r.json()["role"] == "Driver"


def test_get_driver_details_admin_not_found(client, admin_token):
    r = client.get(
        "/drivers/admin/999999",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert r.status_code == 404


def test_get_driver_details_admin_forbidden(
    client, user_token, driver_default
):
    r = client.get(
        f"/drivers/admin/{driver_default.id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )

    assert r.status_code == 403