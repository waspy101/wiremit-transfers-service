import os
from decimal import Decimal

import psycopg
from fastapi import FastAPI, HTTPException, Path
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

from fees import calculate_fee

app = FastAPI(title="Wiremit Transfers Service")

VALID_STATUSES = ["PENDING", "PAID", "FAILED", "CANCELLED"]
MAX_ID = 2_147_483_647  # largest value of a Postgres INTEGER


def get_db():
    """Open a database connection using settings from environment variables."""
    return psycopg.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=os.environ.get("POSTGRES_PORT", "5432"),
        dbname=os.environ.get("POSTGRES_DB", "wiremit"),
        user=os.environ.get("POSTGRES_USER", "wiremit"),
        password=os.environ.get("POSTGRES_PASSWORD", ""),
        row_factory=dict_row,
        connect_timeout=3,
    )


class TransferRequest(BaseModel):
    """The JSON body for POST /transfers. FastAPI checks it for us."""
    customerId: int = Field(ge=1, le=MAX_ID)
    recipientId: int = Field(ge=1, le=MAX_ID)
    amount: Decimal = Field(ge=10, le=1000, decimal_places=2)


@app.exception_handler(RequestValidationError)
def handle_bad_input(request, exc):
    """Turn FastAPI's default 422 into the 400 + clear message the brief asks for."""
    problems = []
    for e in exc.errors():
        field = ".".join(str(part) for part in e["loc"][1:])
        problems.append(f"{field}: {e['msg']}")
    return JSONResponse(status_code=400, content={"error": "; ".join(problems)})


def to_json(row):
    """Convert a database row into the JSON we return. Money is sent as text like "3.00"."""
    return {
        "id": row["id"],
        "customerId": row["customer_id"],
        "recipientId": row["recipient_id"],
        "amount": str(row["amount"]),
        "fee": str(row["fee"]),
        "total": str(row["total"]),
        "status": row["status"],
        "createdAt": row["created_at"].isoformat(),
    }


@app.get("/", include_in_schema=False)
def home():
    """Serve the simple web page (index.html)."""
    return FileResponse("index.html")


@app.get("/health")
def health():
    try:
        with get_db() as conn:
            conn.execute("SELECT 1")
    except Exception:
        raise HTTPException(status_code=503, detail="Database cannot be reached")
    return {"status": "ok"}


@app.post("/transfers", status_code=201)
def create_transfer(body: TransferRequest):
    with get_db() as conn:
        customer = conn.execute(
            "SELECT id FROM customers WHERE id = %s", (body.customerId,)
        ).fetchone()
        if customer is None:
            return JSONResponse(status_code=400, content={"error": "Customer does not exist"})

        # The recipient must belong to this customer
        recipient = conn.execute(
            "SELECT id FROM recipients WHERE id = %s AND customer_id = %s",
            (body.recipientId, body.customerId),
        ).fetchone()
        if recipient is None:
            return JSONResponse(
                status_code=400,
                content={"error": "Recipient does not exist for this customer"},
            )

        fee = calculate_fee(body.amount)
        total = body.amount + fee
        row = conn.execute(
            """INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)
               VALUES (%s, %s, %s, %s, %s, 'PENDING') RETURNING *""",
            (body.customerId, body.recipientId, body.amount, fee, total),
        ).fetchone()
    return to_json(row)


@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int = Path(ge=1, le=MAX_ID)):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM transfers WHERE id = %s", (transfer_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Transfer not found")
    return to_json(row)


@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int = Path(ge=1, le=MAX_ID)):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM transfers WHERE id = %s", (transfer_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Transfer not found")
        if row["status"] != "PENDING":
            raise HTTPException(
                status_code=409,
                detail=f"Only PENDING transfers can be cancelled (this one is {row['status']})",
            )
        # "AND status = 'PENDING'" protects us if two cancel requests arrive at the same time
        row = conn.execute(
            "UPDATE transfers SET status = 'CANCELLED' WHERE id = %s AND status = 'PENDING' RETURNING *",
            (transfer_id,),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=409, detail="Transfer was changed by someone else")
    return to_json(row)


@app.get("/customers/{customer_id}/transfers")
def list_transfers(customer_id: int = Path(ge=1, le=MAX_ID), status: str | None = None):
    if status is not None:
        status = status.upper()
        if status not in VALID_STATUSES:
            return JSONResponse(
                status_code=400,
                content={"error": "status must be one of " + ", ".join(VALID_STATUSES)},
            )

    with get_db() as conn:
        customer = conn.execute("SELECT id FROM customers WHERE id = %s", (customer_id,)).fetchone()
        if customer is None:
            raise HTTPException(status_code=404, detail="Customer not found")

        query = "SELECT * FROM transfers WHERE customer_id = %s"
        params = [customer_id]
        if status:
            query += " AND status = %s"
            params.append(status)
        query += " ORDER BY created_at DESC, id DESC"  # newest first
        rows = conn.execute(query, params).fetchall()
    return [to_json(r) for r in rows]
