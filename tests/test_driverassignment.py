
from app.models.driver_assignment import DriverAssignment
from app.enums.assignment import AssignmentStatus


def test_get_assignments_successful(client, token_driver_default, pending_order_local_2):
    r = client.get(
        "/my/assignments",
        headers={"Authorization": f"Bearer {token_driver_default}"}
    )

    assert r.status_code == 200
    assert r.json() != []

    assignment = r.json()[0]
    assert "order" in assignment
    assert "address_receive" in assignment["order"]
    assert "address_delivery" in assignment["order"]
    assert "description" in assignment["order"]


def test_accept_assignment_successful(db_session, client, token_driver_default, pending_order_local_2):
    r = client.put(
        "/assignments/1/accept",
        headers={"Authorization": f"Bearer {token_driver_default}"}
    )

    assignment = db_session.query(DriverAssignment).filter(
        DriverAssignment.id == 1
    ).first()

    assert r.status_code == 200
    assert "id" in r.json()
    assert assignment.status == AssignmentStatus.TAKEN


def test_accept_assignment_not_found(client, token_driver_default, pending_order_local_2):
    r = client.put(
        "/assignments/110/accept",
        headers={"Authorization": f"Bearer {token_driver_default}"}
    )

    assert r.status_code == 404
    assert r.json()["detail"] == "assignment not found"


def test_accept_assignment_not_yours(client, token_driver_default, pending_order_local):
    r = client.put(
        "/assignments/1/accept",
        headers={"Authorization": f"Bearer {token_driver_default}"}
    )

    assert r.status_code == 404
    assert r.json()["detail"] == "assignment not found"


def test_accept_assignment_not_pending(client, token_driver_default, pending_order_local_2):
    client.put(
        "/assignments/1/accept",
        headers={"Authorization": f"Bearer {token_driver_default}"}
    )

    r = client.put(
        "/assignments/1/accept",
        headers={"Authorization": f"Bearer {token_driver_default}"}
    )

    assert r.status_code == 404
    assert r.json()["detail"] == "assignment not found"


def test_accept_assignment_max_active_orders(
    db_session,
    client,
    token_driver_default,
    pending_order_local_2,
    pending_order_local_3,
    pending_order_local_4,
    pending_order_local_5,
    pending_order_local_6,
    pending_order_local_7
):
    for assignment_id in range(1, 6):
        client.put(
            f"/assignments/{assignment_id}/accept",
            headers={"Authorization": f"Bearer {token_driver_default}"}
        )

    r = client.put(
        "/assignments/6/accept",
        headers={"Authorization": f"Bearer {token_driver_default}"}
    )

    assert r.status_code == 409
    assert r.json()["detail"] == "you can not have more than 5 active orders at the same time"
