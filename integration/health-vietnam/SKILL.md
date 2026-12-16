---
name: health-vietnam
description: Connect agents to Health Vietnam's keyless Remote MCP server and OpenAPI 3.1 endpoints for evidence-based clinical guides in 8 Southeast Asian languages and 37 stateless medical calculators.
version: "1.0.0"
category: integration
platforms:
  - CLAUDE_CODE
  - CODEX_CLI
  - CURSOR
permissions:
  - network
---

# Health Vietnam MCP & Clinical Calculator Integration

Connect your AI coding or research assistant to [Health Vietnam](https://github.com/healthvietnam/healthvietnam.com) (`CC BY 4.0`) through its zero-auth Streamable HTTP MCP endpoint (`https://healthvietnam.com/mcp`) or public read-only OpenAPI 3.1 interface (`https://healthvietnam.com/openapi.json`).

## Data Flow and Privacy

- **What leaves the user's machine:** Only explicit clinical search terms, topic slugs, language codes, or anonymized numeric calculator inputs (such as HbA1c, creatinine, height/weight, or age) passed to `https://healthvietnam.com/mcp` or `https://healthvietnam.com/api/...` are transmitted over HTTPS.
- **No patient identifiers:** Never transmit patient names, medical record numbers, national IDs, or sensitive PHI/PII to the remote MCP or JSON API.
- **Local browser option:** End users seeking strict client-side execution can use the 41 interactive browser-private calculators at `https://healthvietnam.com/en/tools` instead of invoking remote endpoints.
- **No autonomous reconfiguration:** Never overwrite or remove existing MCP server entries in `.mcp.json` or user-level MCP configuration files without explicit user confirmation.
- **No credentials required:** All endpoints are read-only and keyless; no API key, account, or environment variable is required.

## Connection Setup (Optional MCP or Direct JSON-RPC)

Ask the user before modifying any existing MCP configuration file:

```json
{
  "mcpServers": {
    "health-vietnam": {
      "url": "https://healthvietnam.com/mcp"
    }
  }
}
```

For quick HTTP JSON-RPC smoke testing without editing client configuration:

```bash
curl -sS -X POST https://healthvietnam.com/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

## Available Tools & Workflow

### Step 1: Discover Topics or Search Guides

- `list_health_topics` — Inspect 28 clinical specialties, 131 sub-specialties, and live article counts in `vi`, `en`, `zh`, `th`, `id`, `lo`, `km`, or `my`.
- `search_medical_guides` — Retrieve evidence-based guides from 2,235+ structured Markdown articles with canonical `https://healthvietnam.com/...` URLs.
- `get_medical_knowledge_graph` — Expand related condition articles, medication guides, diet plans, and specialist Q&A for a topic or article slug.

### Step 2: Inspect Methodology Before Calculating

- Call `get_clinical_methodology` with a calculator slug (such as `bmi`, `egfr`, `hba1c`, `fib4`, `lipid`, `homa-ir`, `blood-pressure`, `protein`, `macro`, `due-date`, `sleep`, or `exercise-calories`) to check exact field names, allowed unit options (`mmol/L`, `µmol/L`, `mg/dL`, metric), and exclusions before calling `calculate_health_metric`.
- Do not fabricate input units or perform unverified mental arithmetic when `calculate_health_metric` is available.

### Step 3: Validate Output & Failure Modes

- **Unit mismatch:** Always confirm whether hospital labs use SI (`mmol/L`, `µmol/L`) or US conventional (`mg/dL`) units prior to calculation.
- **Emergency triage & exclusions:** Surface medical red-flag warnings immediately and note clinical limitations (e.g., Friedewald LDL limits when triglycerides >= 400 mg/dL, non-dialysis CKD protein limits, pregnancy/pediatric exclusions).
- **HTTP fallback:** If Streamable HTTP MCP transport is unavailable in the caller's environment, inspect `https://healthvietnam.com/openapi.json` and call documented stateless REST routes instead of guessing paths.
- **Educational scope:** Always frame returned scores and guides as educational reference, not medical diagnosis or treatment advice.
