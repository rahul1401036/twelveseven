from app.schemas.contract import DataContractModel, ProposedColumn, Severity, Violation


LOGICAL_TYPE_EQUIVALENTS: dict[str, set[str]] = {
    "string": {"string", "text", "varchar", "char"},
    "integer": {"integer", "int", "bigint", "smallint"},
    "number": {"number", "float", "double", "decimal", "numeric", "real"},
    "boolean": {"boolean", "bool"},
    "timestamp": {"timestamp", "timestamptz", "datetime"},
    "date": {"date"},
    "json": {"json", "jsonb"},
}


def _normalize_type(value: str) -> str:
    text = value.strip().lower()
    for canonical, aliases in LOGICAL_TYPE_EQUIVALENTS.items():
        if text in aliases:
            return canonical
    return text


def _column_map(columns: list[ProposedColumn]) -> dict[str, ProposedColumn]:
    mapped: dict[str, ProposedColumn] = {}
    for col in columns:
        mapped[col.name.lower()] = col
    return mapped


def enforce_contract(contract: DataContractModel, proposed_schema: list[ProposedColumn]) -> list[Violation]:
    violations: list[Violation] = []

    proposed = _column_map(proposed_schema)
    expected_required = [col for col in contract.columns if col.required]

    for expected in contract.columns:
        actual = proposed.get(expected.name.lower())
        if not actual:
            violations.append(
                Violation(
                    severity=Severity.error,
                    code="MISSING_COLUMN",
                    message="Column declared in contract is missing from proposed schema.",
                    column=expected.name,
                )
            )
            continue

        if _normalize_type(expected.logical_type) != _normalize_type(actual.logical_type):
            violations.append(
                Violation(
                    severity=Severity.error,
                    code="TYPE_MISMATCH",
                    message=(
                        f"Expected type '{expected.logical_type}' but received '{actual.logical_type}'."
                    ),
                    column=expected.name,
                )
            )

        if expected.required and not actual.required:
            violations.append(
                Violation(
                    severity=Severity.error,
                    code="REQUIREDNESS_WEAKENED",
                    message="Required column in contract is nullable in proposed schema.",
                    column=expected.name,
                )
            )

    for required_col in expected_required:
        if required_col.name.lower() not in proposed:
            violations.append(
                Violation(
                    severity=Severity.error,
                    code="REQUIRED_COLUMN_REMOVED",
                    message="Required contract column was removed.",
                    column=required_col.name,
                )
            )

    return violations
