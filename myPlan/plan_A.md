# 🛡️ DataContracter
### The Agentic Data Contract Enforcer for Modern Data Teams

**DataContracter** is a proactive data governance platform that treats data as a first-class product. It uses **ODCS v3.1.0** to bind Engineering and Product teams through machine-enforceable agreements, preventing breaking changes before they reach your warehouse.

## 🚀 Key Features
* **Agentic Auto-Generation:** Automatically infers ODCS contracts from existing SQL DDL and dbt models.
* **The "Circuit Breaker":** A CI/CD-integrated API that blocks Pull Requests which violate agreed-upon data schemas.
* **Single-Node Optimization:** Specifically designed for "Small Data" efficiency. Validates data using Postgres to avoid expensive cluster startup costs.
* **Semantic Mediator:** An AI agent that translates technical schema changes into business-impact summaries for Slack/Teams.

## 🛠️ Technical Stack
* **Standard:** [Open Data Contract Standard (ODCS) v3.1.0](https://bitol.io/)
* **Frontend:** Next.js 15, Tailwind CSS, Lucide Icons
* **Backend:** FastAPI (Python), Postgres (Enforcement Engine)
* **Database/Auth:** Supabase
* **Orchestration:** LangGraph (Multi-agent workflows)

## 📂 Data Contract Format (ODCS)
All contracts are stored in version-controlled YAML. Example:
```yaml
apiVersion: v3.1.0
kind: DataContract
id: checkout.orders.v1
schema:
  - name: order_id
    logicalType: string
    required: true
quality:
  - rule: unique
    column: order_id
sla:
  freshness: 1h