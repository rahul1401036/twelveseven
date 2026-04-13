from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Severity(str, Enum):
    error = "error"
    warning = "warning"


class SchemaColumn(BaseModel):
    name: str
    logical_type: str = Field(alias="logicalType")
    required: bool = False

    model_config = ConfigDict(populate_by_name=True)

    @field_validator("name", "logical_type")
    @classmethod
    def not_empty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value


class DataContractModel(BaseModel):
    api_version: str = Field(alias="apiVersion")
    kind: str
    id: str
    columns: list[SchemaColumn] = Field(alias="schema")

    model_config = ConfigDict(populate_by_name=True)


class Violation(BaseModel):
    severity: Severity
    code: str
    message: str
    column: str | None = None


class ValidateContractRequest(BaseModel):
    contract_yaml: str


class ValidateContractResponse(BaseModel):
    valid: bool
    contract_id: str | None = None
    violations: list[Violation] = Field(default_factory=list)


class ProposedColumn(BaseModel):
    name: str
    logical_type: str = Field(alias="logicalType")
    required: bool = False

    model_config = ConfigDict(populate_by_name=True)


class EnforceContractRequest(BaseModel):
    contract_yaml: str
    proposed_schema: list[ProposedColumn]


class EnforceContractResponse(BaseModel):
    allowed: bool
    contract_id: str | None = None
    violations: list[Violation] = Field(default_factory=list)
