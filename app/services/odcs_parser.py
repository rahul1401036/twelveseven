from typing import Any

import yaml
from pydantic import ValidationError

from app.schemas.contract import DataContractModel, Severity, Violation

SUPPORTED_ODCS_VERSION = "v3.1.0"
SUPPORTED_KIND = "DataContract"


def parse_contract_from_yaml(contract_yaml: str) -> tuple[DataContractModel | None, list[Violation]]:
    violations: list[Violation] = []

    if not contract_yaml.strip():
        return None, [
            Violation(
                severity=Severity.error,
                code="EMPTY_CONTRACT",
                message="Contract YAML payload is empty.",
            )
        ]

    try:
        payload: Any = yaml.safe_load(contract_yaml)
    except yaml.YAMLError as exc:
        return None, [
            Violation(
                severity=Severity.error,
                code="INVALID_YAML",
                message=f"Contract YAML could not be parsed: {exc}",
            )
        ]

    if not isinstance(payload, dict):
        return None, [
            Violation(
                severity=Severity.error,
                code="INVALID_CONTRACT_SHAPE",
                message="Top-level contract payload must be a YAML mapping.",
            )
        ]

    try:
        contract = DataContractModel.model_validate(payload)
    except ValidationError as exc:
        for issue in exc.errors():
            location = ".".join(str(v) for v in issue.get("loc", [])) or "root"
            violations.append(
                Violation(
                    severity=Severity.error,
                    code="SCHEMA_VALIDATION_ERROR",
                    message=f"{location}: {issue.get('msg', 'invalid value')}",
                )
            )
        return None, violations

    if contract.kind != SUPPORTED_KIND:
        violations.append(
            Violation(
                severity=Severity.error,
                code="UNSUPPORTED_KIND",
                message=f"Contract kind must be '{SUPPORTED_KIND}'.",
            )
        )

    if contract.api_version != SUPPORTED_ODCS_VERSION:
        violations.append(
            Violation(
                severity=Severity.error,
                code="UNSUPPORTED_ODCS_VERSION",
                message=f"apiVersion must be '{SUPPORTED_ODCS_VERSION}'.",
            )
        )

    has_duplicates = len({col.name.lower() for col in contract.columns}) != len(contract.columns)
    if has_duplicates:
        violations.append(
            Violation(
                severity=Severity.error,
                code="DUPLICATE_COLUMN",
                message="Schema contains duplicate column names.",
            )
        )

    if violations:
        return None, violations

    return contract, []
