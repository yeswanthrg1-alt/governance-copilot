import anthropic
from typing import Iterator, Optional

SYSTEM_PROMPT = """You are a senior data governance expert and technical writer.
You help data teams create high-quality governance documentation including:
- Data dictionaries and business glossaries
- Data contracts between producers and consumers
- Data quality SLAs
- Lineage documentation
- Privacy impact assessments (PII/GDPR)
- Runbooks for data pipelines

Output formats depend on the command used. Always produce documentation that is:
- Clear to business stakeholders (avoid jargon)
- Actionable for engineers
- Compliant with common frameworks (DAMA-DMBOK, GDPR, CCPA)
- Ready for Confluence, Collibra, or GitHub without editing

Format output in clean Markdown unless specified otherwise."""


TEMPLATES = {
    "document_table": """Generate a complete data dictionary entry for this table:

{input}

Include:
1. **Table Overview** — business purpose, grain (what one row represents), update frequency
2. **Column Definitions** — for each column: business name, technical name, data type, description, example values, nullability, PII flag
3. **Business Rules** — key constraints and validation rules
4. **Relationships** — upstream sources, downstream consumers
5. **Data Quality SLA** — freshness, completeness, accuracy targets
6. **Ownership** — data domain, steward, engineering owner
7. **Change Log** — template row

Format as clean Markdown, Confluence-ready.""",

    "data_contract": """Generate a formal data contract for this dataset/API:

{input}

Include:
1. **Contract Metadata** — version, owner, consumers, effective date
2. **Schema Definition** — fields with types, constraints, descriptions
3. **Quality Guarantees** — freshness SLA, null rate thresholds, completeness %
4. **Semantic Versioning Policy** — what constitutes breaking vs non-breaking changes
5. **Consumer Obligations** — how consumers should handle schema evolution
6. **Incident Response** — what happens when SLA is breached
7. **Sign-off block** — Producer / Consumer / Data Steward

Format as a formal document with version header.""",

    "glossary_term": """Define these business/data terms for a company glossary:

{input}

For each term provide:
- **Definition** — plain English, max 3 sentences
- **Domain** — Finance, Risk, Operations, Customer, etc.
- **Synonyms** — alternative names used internally
- **Related Terms** — linked glossary entries
- **Examples** — 1-2 concrete examples
- **Anti-patterns** — common misuses or confusions to avoid
- **Steward** — suggested owner role
- **Source Systems** — where this data lives

Format as a structured Markdown glossary.""",

    "pipeline_runbook": """Generate an operational runbook for this data pipeline:

{input}

Include:
1. **Pipeline Overview** — purpose, schedule, SLA
2. **Architecture Diagram** — text-based ASCII or Mermaid
3. **Dependencies** — upstream data sources, external APIs, infrastructure
4. **Monitoring & Alerts** — what to watch, alert thresholds
5. **Common Failures** — top 5 failure modes with root cause and resolution steps
6. **Escalation Path** — on-call → data engineering → data steward
7. **Recovery Procedures** — how to rerun, backfill, or rollback
8. **Contacts** — owner, backup, stakeholders

Format as an on-call runbook.""",

    "privacy_impact": """Perform a data privacy impact assessment (DPIA) for:

{input}

Include:
1. **Data Inventory** — what PII is collected, stored, or processed
2. **Processing Purposes** — why each PII category is needed
3. **Legal Basis** — GDPR lawful basis (consent, legitimate interest, contract, legal obligation)
4. **Risk Assessment** — likelihood × impact matrix for privacy risks
5. **Mitigation Controls** — encryption, pseudonymization, access controls, retention policies
6. **Data Subject Rights** — how to handle access/deletion/portability requests
7. **Retention Schedule** — how long is data kept and why
8. **Recommendations** — priority actions before go-live

Format as a formal DPIA document.""",
}


def generate_document(doc_type: str, user_input: str, api_key: Optional[str] = None) -> str:
    client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()
    template = TEMPLATES.get(doc_type, TEMPLATES["document_table"])
    prompt = template.format(input=user_input)

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=8096,
        system=[{
            "type": "text",
            "text": SYSTEM_PROMPT,
            "cache_control": {"type": "ephemeral"},
        }],
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def stream_document(doc_type: str, user_input: str, api_key: Optional[str] = None) -> Iterator[str]:
    client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()
    template = TEMPLATES.get(doc_type, TEMPLATES["document_table"])
    prompt = template.format(input=user_input)

    with client.messages.stream(
        model="claude-sonnet-4-6",
        max_tokens=8096,
        system=[{
            "type": "text",
            "text": SYSTEM_PROMPT,
            "cache_control": {"type": "ephemeral"},
        }],
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for text in stream.text_stream:
            yield text
