# DataContracter Backend

FastAPI service that enforces ODCS-style data contracts before schema changes are deployed.

## What this backend does

This service provides the core contract enforcement loop:

1. Parse and validate contract YAML against required ODCS fields.
2. Compare the contract schema with a proposed schema.
3. Return machine-readable violations so CI can block unsafe changes.

The current implementation focuses on the circuit-breaker core and keeps dependencies lightweight.

## Architecture overview

The backend follows a layered structure:

- API layer: HTTP routes and response contracts.
- Schema layer: Pydantic request/response/domain models.
- Service layer: ODCS parsing/validation and schema diff logic.
- Core layer: global app settings.

Folder map:

- app/main.py: FastAPI application bootstrap.
- app/api/router.py: API router composition.
- app/api/routes/health.py: Health endpoint.
- app/api/routes/contracts.py: Contract validation and enforcement endpoints.
- app/schemas/contract.py: Pydantic models for contract payloads and violations.
- app/services/odcs_parser.py: YAML parsing and contract-level validation.
- app/services/schema_diff.py: Schema comparison rules.
- app/core/config.py: Settings (app name, version, API prefix).

## Runtime request flow

### Validate flow

Endpoint: POST /api/v1/contracts/validate

1. Accepts raw contract YAML as a string.
2. Parses YAML safely.
3. Validates structure and required fields with Pydantic.
4. Applies ODCS policy checks:
   - kind must equal DataContract
   - apiVersion must equal v3.1.0
   - contract schema cannot contain duplicate columns (case-insensitive)
5. Returns:
   - valid=true when no violations
   - valid=false with violation list otherwise

### Enforce flow

Endpoint: POST /api/v1/contracts/enforce

1. Parses and validates contract YAML.
2. Compares validated contract columns against proposed_schema.
3. Detects breaking changes:
   - MISSING_COLUMN
   - TYPE_MISMATCH
   - REQUIREDNESS_WEAKENED
   - REQUIRED_COLUMN_REMOVED
4. Returns:
   - allowed=true when no error-severity violations exist
   - allowed=false with violation details for CI gates

## Validation and diff rules in detail

### Contract parsing rules

- Empty payload returns EMPTY_CONTRACT.
- Invalid YAML returns INVALID_YAML.
- Non-object top-level YAML returns INVALID_CONTRACT_SHAPE.
- Field-level validation issues return SCHEMA_VALIDATION_ERROR entries with path context.
- Unsupported kind or apiVersion produce explicit violations.

### Type normalization

Type comparison is semantic rather than strict string equality.
Aliases are normalized before comparison, for example:

- varchar, text, char -> string
- int, bigint, smallint -> integer
- numeric, decimal, real, float, double -> number
- bool -> boolean
- timestamptz, datetime -> timestamp
- jsonb -> json

This avoids false positives when warehouses use equivalent types with different names.

## API contracts

### GET /api/v1/health

Response:

```json
{
  "status": "ok"
}
```

### POST /api/v1/contracts/validate

Request:

```json
{
  "contract_yaml": "apiVersion: v3.1.0\nkind: DataContract\nid: checkout.orders.v1\nschema:\n  - name: order_id\n    logicalType: string\n    required: true"
}
```

Success response:

```json
{
  "valid": true,
  "contract_id": "checkout.orders.v1",
  "violations": []
}
```

Failure response example:

```json
{
  "valid": false,
  "contract_id": null,
  "violations": [
    {
      "severity": "error",
      "code": "UNSUPPORTED_ODCS_VERSION",
      "message": "apiVersion must be 'v3.1.0'.",
      "column": null
    }
  ]
}
```

### POST /api/v1/contracts/enforce

Request:

```json
{
  "contract_yaml": "apiVersion: v3.1.0\nkind: DataContract\nid: checkout.orders.v1\nschema:\n  - name: order_id\n    logicalType: string\n    required: true",
  "proposed_schema": [
    {
      "name": "order_id",
      "logicalType": "varchar",
      "required": true
    }
  ]
}
```

Allowed response:

```json
{
  "allowed": true,
  "contract_id": "checkout.orders.v1",
  "violations": []
}
```

Blocked response example:

```json
{
  "allowed": false,
  "contract_id": "checkout.orders.v1",
  "violations": [
    {
      "severity": "error",
      "code": "MISSING_COLUMN",
      "message": "Column declared in contract is missing from proposed schema.",
      "column": "order_id"
    }
  ]
}
```

## How to run

Install dependencies:

```bash
pip install -r requirements.txt
```

Start server:

```bash
uvicorn app.main:app --reload
```

Open API docs:

- http://127.0.0.1:8000/docs

## Design decisions

- Uses safe YAML parsing to reduce parser-level security risk.
- Keeps business logic in services so routes stay thin and testable.
- Returns structured violation objects rather than plain strings for CI and UI integrations.
- Performs case-insensitive column matching to avoid brittle comparisons.

## Current scope and next extensions

Currently implemented:

- Contract structure validation
- ODCS version/kind checks
- Schema breaking-change detection

Recommended next additions:

1. SQL DDL to contract auto-generation endpoint.
2. GitHub or GitLab PR status endpoint for circuit-breaker automation.
3. Quality and SLA rule enforcement from quality and sla contract sections.
4. Persistent storage and history for contract versions.
5. Test suite for parser and diff edge cases.
