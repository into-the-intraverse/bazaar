import os

import psycopg
from fastapi import APIRouter

from src.api.errors import ApiError

router = APIRouter()


@router.get("/invoices/{invoice_id}")
def read_invoice(invoice_id: int) -> dict:
    with psycopg.connect(os.environ.get("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/postgres")) as conn:
        row = conn.execute("select id, amount_cents from invoices where id = %s", (invoice_id,)).fetchone()
    if row is None:
        raise ApiError(404, "not_found", "No invoice")
    return {"id": row[0], "amount_cents": row[1]}
