from tests.conftest import VALID_CONTRACT_YAML, make_proposed_columns

from app.services.odcs_parser import parse_contract_from_yaml
from app.services.schema_diff import enforce_contract


def _codes(violations):
    return {violation.code for violation in violations}


def _contract():
    contract, violations = parse_contract_from_yaml(VALID_CONTRACT_YAML)
    assert violations == []
    assert contract is not None
    return contract


def test_enforce_allows_semantically_equivalent_types():
    violations = enforce_contract(_contract(), make_proposed_columns(order_id_type="varchar"))
    assert violations == []


def test_enforce_flags_missing_column():
    proposed = make_proposed_columns()
    proposed = [col for col in proposed if col.name != "payload"]

    violations = enforce_contract(_contract(), proposed)

    assert "MISSING_COLUMN" in _codes(violations)


def test_enforce_flags_type_mismatch():
    violations = enforce_contract(_contract(), make_proposed_columns(order_id_type="integer"))

    assert "TYPE_MISMATCH" in _codes(violations)


def test_enforce_flags_requiredness_weakened():
    violations = enforce_contract(_contract(), make_proposed_columns(created_at_required=False))

    assert "REQUIREDNESS_WEAKENED" in _codes(violations)


def test_enforce_flags_required_column_removed():
    proposed = make_proposed_columns()
    proposed = [col for col in proposed if col.name != "created_at"]

    violations = enforce_contract(_contract(), proposed)

    codes = _codes(violations)
    assert "REQUIRED_COLUMN_REMOVED" in codes
    assert "MISSING_COLUMN" in codes
