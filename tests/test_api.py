import pytest
import psycopg
from fastapi.testclient import TestClient

from main import app, get_db

client = TestClient(app)
SCHEMA = open("schema.sql").read()


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    """Build empty tables once. WARNING: this wipes the database it connects to,
    so only run the tests against a throwaway test database."""
    with get_db() as conn:
        conn.execute("DROP SCHEMA public CASCADE")
        conn.execute("CREATE SCHEMA public")
        conn.execute(SCHEMA)


@pytest.fixture(autouse=True)
def test_data():
    """Before every test: empty tables, then 2 customers each with 1 recipient."""
    with get_db() as conn:
        conn.execute("TRUNCATE transfers, recipients, customers RESTART IDENTITY CASCADE")
        conn.execute("INSERT INTO customers (full_name, email) VALUES ('Ann', 'ann@test.com'), ('Ben', 'ben@test.com')")
        conn.execute("INSERT INTO recipients (customer_id, full_name) VALUES (1, 'Ann Friend'), (2, 'Ben Friend')")


def make_transfer(amount):
    return client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": amount})


def test_home_page_is_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "Wiremit Transfers" in response.text


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_create_transfer():
    response = make_transfer(100)
    assert response.status_code == 201
    data = response.json()
    assert data["fee"] == "3.00"
    assert data["total"] == "103.00"
    assert data["status"] == "PENDING"


def test_minimum_fee():
    data = make_transfer(50).json()
    assert data["fee"] == "2.00"
    assert data["total"] == "52.00"


@pytest.mark.parametrize("amount", [9.99, 1000.01, 0, -5, "abc", 10.001])
def test_invalid_amount_gives_400(amount):
    response = make_transfer(amount)
    assert response.status_code == 400
    assert "amount" in response.json()["error"]


def test_missing_fields_gives_400():
    assert client.post("/transfers", json={}).status_code == 400


def test_unknown_customer_gives_400():
    response = client.post("/transfers", json={"customerId": 99, "recipientId": 1, "amount": 50})
    assert response.status_code == 400


def test_recipient_of_another_customer_gives_400():
    # recipient 2 belongs to customer 2, not customer 1
    response = client.post("/transfers", json={"customerId": 1, "recipientId": 2, "amount": 50})
    assert response.status_code == 400


def test_get_transfer():
    transfer_id = make_transfer(100).json()["id"]
    assert client.get(f"/transfers/{transfer_id}").json()["amount"] == "100.00"
    assert client.get("/transfers/999").status_code == 404


def test_cancel_transfer():
    transfer_id = make_transfer(100).json()["id"]
    response = client.patch(f"/transfers/{transfer_id}/cancel")
    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"
    # cancelling again must fail, it is no longer PENDING
    assert client.patch(f"/transfers/{transfer_id}/cancel").status_code == 409
    assert client.patch("/transfers/999/cancel").status_code == 404


def test_cannot_cancel_paid_transfer():
    transfer_id = make_transfer(100).json()["id"]
    with get_db() as conn:
        conn.execute("UPDATE transfers SET status = 'PAID' WHERE id = %s", (transfer_id,))
    assert client.patch(f"/transfers/{transfer_id}/cancel").status_code == 409


def test_list_transfers_newest_first_with_filter():
    first = make_transfer(20).json()["id"]
    second = make_transfer(30).json()["id"]
    client.patch(f"/transfers/{first}/cancel")

    all_ids = [t["id"] for t in client.get("/customers/1/transfers").json()]
    assert all_ids == [second, first]

    cancelled = client.get("/customers/1/transfers?status=CANCELLED").json()
    assert [t["id"] for t in cancelled] == [first]

    assert client.get("/customers/1/transfers?status=WRONG").status_code == 400
    assert client.get("/customers/999/transfers").status_code == 404
