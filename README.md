# governance-copilot

A Streamlit app powered by Claude that generates enterprise-grade data governance documentation in seconds. Describe your table, pipeline, or dataset — get a Confluence-ready data dictionary, data contract, runbook, or GDPR privacy assessment.

Built by someone who spent years writing governance docs manually at a financial firm. This is the tool that should have existed from day one.

## Features

- **Document a Table** — full data dictionary: column definitions, business rules, SLA, ownership
- **Data Contract** — formal producer-consumer contract with schema, quality guarantees, versioning policy
- **Glossary Terms** — structured business glossary entries with definitions, synonyms, anti-patterns
- **Pipeline Runbook** — operational runbook with monitoring, failure modes, escalation paths
- **Privacy Impact Assessment** — GDPR-aligned DPIA with risk matrix and remediation controls
- Streaming output — see the document as Claude writes it
- One-click download as Markdown
- Claude prompt caching for fast, cost-efficient repeated runs

## Install

```bash
pip install -r requirements.txt
```

## Run

```bash
export ANTHROPIC_API_KEY=your_key
streamlit run app.py
```

Then open http://localhost:8501

## CLI Mode

```bash
# Generate from CLI (no browser needed)
python -m copilot.agent document_table "Table: transactions, columns: id, amount, date, status"
```

## Screenshot

```
┌─────────────────────────────────────────────────────┐
│  🏛️ Governance Copilot                              │
│                                                     │
│  [Input: describe your table]  [Generated docs]    │
│                                                     │
│  ✨ Generate Documentation                          │
└─────────────────────────────────────────────────────┘
```

## Stack

- `anthropic` — Claude claude-sonnet-4-6 with prompt caching + streaming
- `streamlit` — web UI
- No database, no backend — just Claude + your schema

## Environment Variables

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Required (or enter in the UI) |
