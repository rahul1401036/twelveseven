from fastapi.testclient import TestClient

from app.main import app
from app.schemas.contract import ProposedColumn

VALID_CONTRACT_YAML = """apiVersion: v3.1.0
kind: DataContract
id: checkout.orders.v1
schema:
  - name: order_id
    logicalType: string
    required: true
  - name: created_at
    logicalType: timestamp
    required: true
  - name: payload
    logicalType: json
    required: false
"""


def make_proposed_columns(
  *, order_id_type: str = "varchar", created_at_required: bool = True
) -> list[ProposedColumn]:
  return [
    ProposedColumn(name="order_id", logicalType=order_id_type, required=True),
    ProposedColumn(name="created_at", logicalType="timestamptz", required=created_at_required),
    ProposedColumn(name="payload", logicalType="jsonb", required=False),
  ]


def make_proposed_schema(*, order_id_type: str = "varchar", created_at_required: bool = True) -> list[dict]:
  return [column.model_dump(by_alias=True) for column in make_proposed_columns(order_id_type=order_id_type, created_at_required=created_at_required)]


def make_client() -> TestClient:
    return TestClient(app)
