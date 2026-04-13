from fastapi import APIRouter

from app.schemas.contract import (
    EnforceContractRequest,
    EnforceContractResponse,
    Severity,
    ValidateContractRequest,
    ValidateContractResponse,
)
from app.services.odcs_parser import parse_contract_from_yaml
from app.services.schema_diff import enforce_contract

router = APIRouter()


@router.post("/validate", response_model=ValidateContractResponse)
def validate_contract(payload: ValidateContractRequest) -> ValidateContractResponse:
    contract, violations = parse_contract_from_yaml(payload.contract_yaml)
    if violations:
        return ValidateContractResponse(valid=False, violations=violations)

    return ValidateContractResponse(valid=True, contract_id=contract.id)


@router.post("/enforce", response_model=EnforceContractResponse)
def enforce_contract_change(payload: EnforceContractRequest) -> EnforceContractResponse:
    contract, violations = parse_contract_from_yaml(payload.contract_yaml)
    if violations:
        return EnforceContractResponse(allowed=False, violations=violations)

    enforcement_violations = enforce_contract(contract, payload.proposed_schema)
    has_errors = any(v.severity == Severity.error for v in enforcement_violations)

    return EnforceContractResponse(
        allowed=not has_errors,
        contract_id=contract.id,
        violations=enforcement_violations,
    )
