from tests.conftest import VALID_CONTRACT_YAML

from app.services.odcs_parser import parse_contract_from_yaml


def _codes(violations):
    return {violation.code for violation in violations}


def test_parse_valid_contract_returns_contract():
    contract, violations = parse_contract_from_yaml(VALID_CONTRACT_YAML)

    assert contract is not None
    assert violations == []
    assert contract.id == "checkout.orders.v1"
    assert len(contract.columns) == 3


def test_parse_empty_contract_returns_empty_contract_violation():
    contract, violations = parse_contract_from_yaml("   ")

    assert contract is None
    assert _codes(violations) == {"EMPTY_CONTRACT"}


def test_parse_invalid_yaml_returns_invalid_yaml_violation():
    contract, violations = parse_contract_from_yaml("apiVersion: [")

    assert contract is None
    assert _codes(violations) == {"INVALID_YAML"}


def test_parse_non_mapping_yaml_returns_shape_violation():
    contract, violations = parse_contract_from_yaml("- item1\n- item2")

    assert contract is None
    assert _codes(violations) == {"INVALID_CONTRACT_SHAPE"}


def test_parse_unsupported_kind_returns_violation():
    contract_yaml = VALID_CONTRACT_YAML.replace("kind: DataContract", "kind: OtherContract")

    contract, violations = parse_contract_from_yaml(contract_yaml)

    assert contract is None
    assert "UNSUPPORTED_KIND" in _codes(violations)


def test_parse_unsupported_version_returns_violation():
    contract_yaml = VALID_CONTRACT_YAML.replace("apiVersion: v3.1.0", "apiVersion: v2.0.0")

    contract, violations = parse_contract_from_yaml(contract_yaml)

    assert contract is None
    assert "UNSUPPORTED_ODCS_VERSION" in _codes(violations)


def test_parse_duplicate_columns_returns_violation_case_insensitive():
    duplicate_yaml = """apiVersion: v3.1.0
kind: DataContract
id: checkout.orders.v1
schema:
  - name: order_id
    logicalType: string
    required: true
  - name: ORDER_ID
    logicalType: string
    required: false
"""
    contract, violations = parse_contract_from_yaml(duplicate_yaml)

    assert contract is None
    assert _codes(violations) == {"DUPLICATE_COLUMN"}
