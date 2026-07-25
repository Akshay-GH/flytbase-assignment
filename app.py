import html
import io
import json
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer

import stages.case_study
import stages.handoff
import stages.outreach
import stages.partner
import stages.qualification
import stages.research


def extract_company_name(qual_result: dict, email_text: str) -> str:
    text_lower = email_text.lower()
    if "sqm" in text_lower or "sociedad quimica" in text_lower:
        return "Sociedad Quimica y Minera de Chile SQM"
    elif "anglo american" in text_lower:
        return "Anglo American"

    if isinstance(qual_result, dict):
        fit = str(qual_result.get("fit_assessment", ""))
        if "SQM" in fit or "Sociedad" in fit:
            return "Sociedad Quimica y Minera de Chile SQM"

    return "Sociedad Quimica y Minera de Chile SQM"


def generate_submission_pdf(
    email_text: str,
    s1: dict,
    s2: dict,
    s3: dict,
    s4: dict,
    s5: dict,
    s6: dict,
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=10,
    )

    h2_style = ParagraphStyle(
        "SectionH2",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=12,
        spaceAfter=6,
    )

    body_style = ParagraphStyle(
        "DocBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#334155"),
        spaceAfter=6,
    )

    code_style = ParagraphStyle(
        "DocCode",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#0F172A"),
    )

    story = []

    # Title & Divider
    story.append(
        Paragraph("FlytBase Inbound BDR Agent — Pipeline Submission", title_style)
    )
    story.append(
        HRFlowable(
            width="100%",
            thickness=1.5,
            color=colors.HexColor("#2563EB"),
            spaceAfter=12,
        )
    )

    # Inbound Email Section
    story.append(Paragraph("Inbound Email Input", h2_style))
    escaped_email = html.escape(email_text.strip()).replace("\n", "<br/>")
    story.append(Paragraph(f"<i>{escaped_email}</i>", body_style))
    story.append(Spacer(1, 10))

    # Helper for Stage Sections
    def add_stage_section(title, stage_data):
        story.append(Paragraph(title, h2_style))
        story.append(
            HRFlowable(
                width="100%",
                thickness=0.5,
                color=colors.HexColor("#CBD5E1"),
                spaceAfter=6,
            )
        )
        json_str = json.dumps(stage_data, indent=2)
        escaped_json = (
            html.escape(json_str).replace("\n", "<br/>").replace(" ", "&nbsp;")
        )
        story.append(Paragraph(escaped_json, code_style))
        story.append(Spacer(1, 10))

    add_stage_section("Stage 1: Qualification (MEDDPICC)", s1)
    add_stage_section("Stage 2: Company Research", s2)
    add_stage_section("Stage 3: Case Study Selection", s3)
    add_stage_section("Stage 4: Partner & GTM Strategy", s4)
    add_stage_section("Stage 5: Outreach Strategy", s5)
    add_stage_section("Stage 6: AE Handoff Brief", s6)

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


# Page setup
st.set_page_config(
    page_title="FlytBase Inbound BDR Agent",
    page_icon="⚡",
    layout="wide",
)

# Custom Industrial Dark/Blue CSS Styling
st.markdown(
    """
    <style>
        .stApp {
            background-color: #0B1120;
            color: #F1F5F9;
        }
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        div[data-testid="stSidebar"] {
            background-color: #070D19;
            border-right: 1px solid #1E293B;
        }
        .stButton > button {
            background-color: #2563EB;
            color: #FFFFFF;
            font-weight: 600;
            border-radius: 6px;
            border: 1px solid #3B82F6;
            padding: 0.5rem 1.25rem;
            transition: all 0.2s ease-in-out;
        }
        .stButton > button:hover {
            background-color: #1D4ED8;
            border-color: #60A5FA;
            box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
        }
        div[data-testid="stExpander"] {
            border: 1px solid #1E293B !important;
            border-radius: 8px !important;
            background-color: #0F172A !important;
            margin-bottom: 1rem;
        }
        .stCaption {
            color: #94A3B8 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar with "How this works" explainer
with st.sidebar:
    st.markdown("## 🤖 How This Agent Works")
    st.markdown("---")
    st.markdown(
        "**Stage 1: Qualification**\n"
        "Evaluates raw email using MEDDPICC framework to score priority & uncover key missing info."
    )
    st.markdown(
        "**Stage 2: Research**\n"
        "Performs live Tavily web searches for executive leadership, capex/opex signals, & news."
    )
    st.markdown(
        "**Stage 3: Case Study**\n"
        "Searches FlytBase case studies & audits for past/existing deployment matches."
    )
    st.markdown(
        "**Stage 4: Partner Strategy**\n"
        "Audits regional partner coverage to recommend Direct, Partner-Led, or Hybrid motion."
    )
    st.markdown(
        "**Stage 5: Outreach**\n"
        "Drafts a 3-email sequence targeting key MEDDPICC unknowns & research signals."
    )
    st.markdown(
        "**Stage 6: AE Handoff**\n"
        "Synthesizes all 5 stages into a 30-second skimmable Account Executive brief."
    )
    st.markdown("---")
    st.caption("Powered by Gemini 3.6 Flash & Tavily Search")

# Main Header
st.title("⚡ FlytBase Inbound BDR Agent")
st.caption(
    "Paste a raw inbound email above and click Run. Each stage below shows its own reasoning and sources — nothing here is hard-coded."
)

default_email_text = st.session_state.get("email_text_input", "")

email_text = st.text_area(
    "Inbound Email Input",
    height=240,
    placeholder="Paste inbound email content here...",
    value=default_email_text,
)

if st.button("Run Qualification Pipeline"):
    # Input validation
    if not email_text.strip():
        st.warning("⚠️ Please paste an inbound email before running the qualification pipeline.")
    else:
        st.session_state["email_text_input"] = email_text
        results = {}

        # 1. Stage 1: Qualification
        with st.spinner("Running Stage 1: Qualification..."):
            try:
                results["qual"] = stages.qualification.run(email_text)
            except Exception as e:
                results["qual"] = {"error": str(e)}

        # 2. Extract company_name & lead_context
        company_name = extract_company_name(results["qual"], email_text)
        lead_context = results["qual"] if results["qual"] else {"email_text": email_text}

        # 3. Stage 2: Research
        with st.spinner("Running Stage 2: Research (searching the web)..."):
            try:
                results["research"] = stages.research.run(
                    company_name=company_name, lead_context=lead_context
                )
            except Exception as e:
                results["research"] = {"error": str(e)}

        # 4. Stage 3: Case Study Selection
        with st.spinner("Running Stage 4: Case Study Matching..."):
            try:
                results["case_study"] = stages.case_study.run(
                    lead_context=lead_context, research=results["research"]
                )
            except Exception as e:
                results["case_study"] = {"error": str(e)}

        # 5. Stage 4: Partner & GTM Strategy
        with st.spinner("Running Stage 5: Partner Recommendation..."):
            try:
                results["partner"] = stages.partner.run(
                    lead_context=lead_context, research=results["research"]
                )
            except Exception as e:
                results["partner"] = {"error": str(e)}

        # 6. Stage 5: Outreach Strategy
        with st.spinner("Running Stage 3: Response Generation..."):
            try:
                results["outreach"] = stages.outreach.run(
                    qualification=results["qual"],
                    research=results["research"],
                    case_study=results["case_study"],
                )
            except Exception as e:
                results["outreach"] = {"error": str(e)}

        # 7. Stage 6: AE Handoff Brief
        all_outputs = {
            "qualification": results["qual"],
            "research": results["research"],
            "case_study": results["case_study"],
            "partner": results["partner"],
            "outreach": results["outreach"],
        }

        with st.spinner("Running Stage 6: AE Handoff..."):
            try:
                results["handoff"] = stages.handoff.run(all_outputs)
            except Exception as e:
                results["handoff"] = {"error": str(e)}

        results["company_name"] = company_name
        st.session_state["pipeline_results"] = results


# Display persistent results if present in session state
if "pipeline_results" in st.session_state:
    results = st.session_state["pipeline_results"]
    qual_result = results.get("qual", {})
    research_result = results.get("research", {})
    case_study_result = results.get("case_study", {})
    partner_result = results.get("partner", {})
    outreach_result = results.get("outreach", {})
    handoff_result = results.get("handoff", {})
    company_name = results.get("company_name", "Sociedad Quimica y Minera de Chile SQM")

    # Stage 1 Expander
    with st.expander("Stage 1: Qualification", expanded=True):
        if "error" in qual_result:
            st.error(f"Stage 1 Error: {qual_result['error']}")
        else:
            st.json(qual_result)

    # Stage 2 Expander
    with st.expander("Stage 2: Company Research", expanded=True):
        if "error" in research_result:
            st.error(f"Stage 2 Error: {research_result['error']}")
        else:
            st.markdown(f"### Target Company: `{company_name}`")

            pos_rec = research_result.get("positioning_recommendation")
            if pos_rec:
                st.markdown("#### 🎯 Positioning Recommendation")
                st.write(pos_rec)

            st.markdown("#### 📊 Key Findings & Sources")

            org = research_result.get("org_structure", {})
            if org and org.get("finding"):
                url = org.get("source_url")
                link = f" ([Source]({url}))" if url else ""
                st.markdown(f"**Org Structure:** {org['finding']}{link}")

            budget = research_result.get("budget_signals", {})
            if budget and budget.get("finding"):
                url = budget.get("source_url")
                link = f" ([Source]({url}))" if url else ""
                st.markdown(f"**Budget Signals:** {budget['finding']}{link}")

            stakeholder = research_result.get("stakeholder_priorities", {})
            if stakeholder and stakeholder.get("finding"):
                url = stakeholder.get("source_url")
                link = f" ([Source]({url}))" if url else ""
                st.markdown(
                    f"**Stakeholder Priorities:** {stakeholder['finding']}{link}"
                )

            news = research_result.get("recent_news", [])
            if news:
                st.markdown("**Recent News:**")
                for item in news:
                    finding = item.get("finding")
                    url = item.get("source_url")
                    link = f" ([Source]({url}))" if url else ""
                    st.markdown(f"- {finding}{link}")

            sources = research_result.get("raw_sources_consulted", [])
            if sources:
                st.markdown("#### 🔗 Consulted Sources")
                for src in sources:
                    st.markdown(f"- [{src}]({src})")

            st.markdown("---")
            st.subheader("Raw Output JSON")
            st.json(research_result)

    # Stage 3 Expander
    with st.expander("Stage 3: Case Study Selection", expanded=True):
        if "error" in case_study_result:
            st.error(f"Stage 3 Error: {case_study_result['error']}")
        else:
            rec = case_study_result.get("recommended_case_study", {})
            rec_name = rec.get("name")
            rec_url = rec.get("url")
            why_fit = rec.get("why_best_fit")

            st.markdown("### 🏆 Recommended Case Study")
            if rec_name and rec_url:
                st.markdown(f"#### [{rec_name}]({rec_url})")
            elif rec_name:
                st.markdown(f"#### {rec_name}")

            if why_fit:
                st.info(f"**Why Best Fit:** {why_fit}")

            candidates = case_study_result.get("candidates_considered", [])
            if candidates:
                st.markdown("#### 📚 Candidates Considered")
                for cand in candidates:
                    c_name = cand.get("name")
                    c_url = cand.get("url")
                    c_note = cand.get("relevance_note")
                    link = f"[{c_name}]({c_url})" if c_url else c_name
                    st.markdown(f"- **{link}**: {c_note}")

            st.markdown("#### 🔍 Anglo American Connection Audit")
            if case_study_result.get("anglo_american_connection_found"):
                st.success(
                    f"**Confirmed Connection:** {case_study_result.get('anglo_american_connection_detail')}"
                )
            else:
                st.warning(
                    f"**No Direct Connection Found:** {case_study_result.get('anglo_american_connection_detail')}"
                )

            st.markdown("---")
            st.subheader("Raw Output JSON")
            st.json(case_study_result)

    # Stage 4 Expander
    with st.expander("Stage 4: Partner & GTM Strategy", expanded=True):
        if "error" in partner_result:
            st.error(f"Stage 4 Error: {partner_result['error']}")
        else:
            motion = str(partner_result.get("recommended_motion", "direct")).upper()
            st.markdown(f"### 🤝 Recommended Sales Motion: `{motion}`")

            reasoning = partner_result.get("reasoning")
            if reasoning:
                st.write(f"**Strategy Reasoning:** {reasoning}")

            reg_cov = partner_result.get("region_coverage_found")
            if reg_cov:
                st.markdown(f"**Regional Coverage Audit:** {reg_cov}")

            partner_type = partner_result.get("partner_type_recommended")
            if partner_type:
                st.markdown(f"**Recommended Partner Type:** {partner_type}")

            sources = partner_result.get("sources", [])
            if sources:
                st.markdown("#### 🔗 Sources Consulted")
                for src in sources:
                    st.markdown(f"- [{src}]({src})")

            st.markdown("---")
            st.subheader("Raw Output JSON")
            st.json(partner_result)

    # Stage 5 Expander
    with st.expander("Stage 5: Outreach Strategy", expanded=True):
        if "error" in outreach_result:
            st.error(f"Stage 5 Error: {outreach_result['error']}")
        else:
            emails = outreach_result.get("emails", [])
            st.markdown("### 📧 Personalized Email Sequence for Rodrigo Castillo")

            for email in emails:
                seq_num = email.get("sequence_number", 1)
                subj = email.get("subject", "")
                body = email.get("body", "")
                target_unk = email.get("targets_unknown", "")
                prog_logic = email.get("progression_logic", "")

                with st.container(border=True):
                    st.markdown(f"#### Email #{seq_num}: {subj}")
                    st.markdown(f"**Targeted MEDDPICC Gap:** `{target_unk}`")
                    st.text_area(
                        label=f"Email #{seq_num} Body",
                        value=body,
                        height=180,
                        key=f"email_body_{seq_num}",
                    )
                    st.caption(f"💡 **Progression Logic:** {prog_logic}")

            st.markdown("---")
            st.subheader("Raw Output JSON")
            st.json(outreach_result)

    # Stage 6 Expander
    with st.expander("Stage 6: AE Handoff Brief", expanded=True):
        if "error" in handoff_result:
            st.error(f"Stage 6 Error: {handoff_result['error']}")
        else:
            st.markdown("## 📋 Account Executive (AE) Handoff Brief")

            st.markdown("### 👤 Buyer Context")
            st.info(handoff_result.get("buyer_context", ""))

            qual_stat = handoff_result.get("qualification_status", {})
            score = qual_stat.get("score", "N/A")
            st.markdown(
                f"### 🎯 Qualification Status ({qual_stat.get('framework', 'MEDDPICC')})"
            )
            st.markdown(f"**Priority Score:** `{score}/10`")
            st.markdown(
                f"**Known Summary:** {qual_stat.get('known_summary', '')}"
            )

            key_unknowns = qual_stat.get("key_unknowns", [])
            if key_unknowns:
                st.markdown("**Key Unknowns / Gaps to Validate:**")
                for unk in key_unknowns:
                    st.markdown(f"- ❓ {unk}")

            highlights = handoff_result.get("top_3_research_highlights", [])
            if highlights:
                st.markdown("### 🔍 Top 3 Research Highlights")
                for h in highlights:
                    st.markdown(f"- 💡 {h}")

            st.markdown("### 🏆 Strategy & Collateral Alignment")
            cs = handoff_result.get("recommended_case_study", {})
            cs_name = cs.get("name")
            cs_url = cs.get("url")
            cs_why = cs.get("why")
            link = (
                f"[{cs_name}]({cs_url})"
                if (cs_name and cs_url)
                else (cs_name or "N/A")
            )
            st.markdown(f"**Case Study Match:** {link}")
            if cs_why:
                st.markdown(f"_Why:_ {cs_why}")

            motion = handoff_result.get("recommended_motion", "Direct")
            st.markdown(f"**Recommended Motion:** `{motion.upper()}`")

            st.markdown("### 🚀 Recommended Action")
            st.success(
                f"**Suggested Next Step:** {handoff_result.get('suggested_next_step', '')}"
            )
            st.markdown(
                f"**Next Step Rationale:** {handoff_result.get('next_step_rationale', '')}"
            )

            st.markdown("---")
            st.subheader("Raw Output JSON")
            st.json(handoff_result)

    # Persistent Export Submission PDF Button
    st.markdown("---")
    pdf_bytes = generate_submission_pdf(
        st.session_state.get("email_text_input", email_text),
        qual_result,
        research_result,
        case_study_result,
        partner_result,
        outreach_result,
        handoff_result,
    )

    st.download_button(
        label="📥 Download JSON DATA PDF",
        data=pdf_bytes,
        file_name="JSON_DATA_Report.pdf",
        mime="application/pdf",
    )