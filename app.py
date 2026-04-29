import os
import streamlit as st
from copilot.agent import stream_document, TEMPLATES

st.set_page_config(
    page_title="Governance Copilot",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

MODES = {
    "📋 Document a Table": "document_table",
    "📄 Data Contract": "data_contract",
    "📚 Glossary Terms": "glossary_term",
    "🔧 Pipeline Runbook": "pipeline_runbook",
    "🔒 Privacy Impact Assessment": "privacy_impact",
}

PLACEHOLDERS = {
    "document_table": """Table name: customer_transactions
Columns: transaction_id (PK), customer_id (FK→customers), amount DECIMAL, type VARCHAR (DEBIT/CREDIT), status VARCHAR, created_at TIMESTAMP
Domain: Finance
Update frequency: Real-time via Kafka
Source: Payment processing system""",

    "data_contract": """Dataset: daily_account_summary
Producer team: Data Engineering
Consumer teams: Risk Analytics, Reporting, ML Platform
Fields: account_id, date, opening_balance, closing_balance, transaction_count, total_debits, total_credits
SLA: Available by 8am EST daily, <0.1% null rate on balance fields""",

    "glossary_term": """Terms to define:
- Net Asset Value (NAV)
- Settlement Date
- Risk-Adjusted Return
- Data Steward""",

    "pipeline_runbook": """Pipeline: customer_risk_score_refresh
Schedule: Daily at 2am EST
Source: transactions, accounts, customer_profile (Redshift)
Target: risk_scores table (Redshift)
SLA: Must complete by 6am EST
Owner: Data Engineering
Tech stack: AWS Glue, Python, Redshift""",

    "privacy_impact": """System: Customer KYC & AML Screening Platform
PII collected: Full name, DOB, SSN, address, phone, email, government ID images
Purpose: Regulatory compliance, fraud prevention, account opening
Users: Compliance team, automated screening system
Data shared with: Third-party identity verification vendor, regulators on request""",
}

with st.sidebar:
    st.title("🏛️ Governance Copilot")
    st.caption("AI-powered data governance documentation")
    st.divider()

    api_key = st.text_input(
        "Anthropic API Key",
        value=os.environ.get("ANTHROPIC_API_KEY", ""),
        type="password",
        help="Get yours at console.anthropic.com",
    )

    st.divider()
    st.markdown("**Document Types**")
    mode_label = st.radio("", list(MODES.keys()), label_visibility="collapsed")
    doc_type = MODES[mode_label]

    st.divider()
    st.markdown("**Export**")
    export_format = st.selectbox("Format", ["Markdown", "Confluence Wiki", "Plain Text"])

    st.divider()
    st.caption("Built with Claude claude-sonnet-4-6 + prompt caching")


st.title(mode_label)

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("Input")
    placeholder = PLACEHOLDERS.get(doc_type, "Describe your data asset...")
    user_input = st.text_area(
        "Describe your data asset, table, pipeline, or terms:",
        value="",
        placeholder=placeholder,
        height=300,
    )

    generate_btn = st.button("✨ Generate Documentation", type="primary", use_container_width=True)

with col2:
    st.subheader("Generated Documentation")

    if generate_btn:
        if not api_key:
            st.error("Please enter your Anthropic API key in the sidebar.")
        elif not user_input.strip():
            st.warning("Please describe your data asset first.")
        else:
            output_area = st.empty()
            full_output = ""

            with st.spinner("Claude is writing your documentation..."):
                try:
                    for chunk in stream_document(doc_type, user_input, api_key):
                        full_output += chunk
                        output_area.markdown(full_output)

                    st.success("Documentation generated!")

                    st.download_button(
                        label="📥 Download",
                        data=full_output,
                        file_name=f"{doc_type}_output.md",
                        mime="text/markdown",
                    )
                except Exception as e:
                    st.error(f"Error: {e}")
    else:
        st.info("Fill in the input on the left and click **Generate Documentation**.")
        st.markdown("---")
        st.markdown("**What this generates:**")

        examples = {
            "document_table": "Complete data dictionary with column definitions, business rules, SLA, and ownership",
            "data_contract": "Formal contract with schema, quality guarantees, versioning policy, and sign-off block",
            "glossary_term": "Structured glossary entries with definitions, synonyms, examples, and anti-patterns",
            "pipeline_runbook": "Operational runbook with monitoring, failure modes, escalation path, and recovery steps",
            "privacy_impact": "GDPR-aligned DPIA with risk matrix, legal basis, controls, and recommendations",
        }
        st.markdown(examples.get(doc_type, ""))
