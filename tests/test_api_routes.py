from tests.conftest import VALID_CONTRACT_YAML, make_client, make_proposed_schema


def _codes(response_json: dict) -> set[str]:
    return {item["code"] for item in response_json["violations"]}


def test_health_endpoint_returns_ok():
    client = make_client()
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_validate_endpoint_accepts_valid_contract():
    client = make_client()
    response = client.post("/api/v1/contracts/validate", json={"contract_yaml": VALID_CONTRACT_YAML})

    assert response.status_code == 200
    payload = response.json()
    assert payload["valid"] is True
    assert payload["contract_id"] == "checkout.orders.v1"
    assert payload["violations"] == []


def test_validate_endpoint_rejects_invalid_contract():
    client = make_client()
    response = client.post("/api/v1/contracts/validate", json={"contract_yaml": "apiVersion: ["})

    assert response.status_code == 200
    payload = response.json()
    assert payload["valid"] is False
    assert "INVALID_YAML" in _codes(payload)


def test_enforce_endpoint_allows_non_breaking_change():
    client = make_client()
    response = client.post(
        "/api/v1/contracts/enforce",
        json={"contract_yaml": VALID_CONTRACT_YAML, "proposed_schema": make_proposed_schema()},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["allowed"] is True
    assert payload["contract_id"] == "checkout.orders.v1"
    assert payload["violations"] == []


def test_enforce_endpoint_blocks_breaking_change():
    client = make_client()
    proposed = make_proposed_schema(order_id_type="integer")

    response = client.post(
        "/api/v1/contracts/enforce",
        json={"contract_yaml": VALID_CONTRACT_YAML, "proposed_schema": proposed},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["allowed"] is False
    assert "TYPE_MISMATCH" in _codes(payload)