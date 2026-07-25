# ⚡ FlytBase Inbound BDR Agent

An autonomous multi-stage Sales Development Representative (SDR/BDR) AI agent built for **FlytBase** — the leading autonomous drone-in-a-box inspection platform. 

The application ingests raw inbound sales emails, executes live web research, matches relevant case studies, audits partner coverage, drafts personalized multi-touch outreach sequences, and generates a skimmable Account Executive (AE) handoff brief.

---

## 🌐 Live Demo

🔗 **[Live Demo Application](YOUR_LIVE_LINK_HERE)** *(Update with your deployed Streamlit URL)*

---

## 🏗️ Architecture & Pipeline Overview

The application is structured into a modular 6-stage pipeline, orchestrated through Streamlit with progressive state persistence (`st.session_state`), fault-tolerant error boundaries, and structured JSON output schemas via Pydantic.

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           RAW INBOUND EMAIL INPUT                               │
└────────────────────────────────────────┬────────────────────────────────────────┘
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ STAGE 1: QUALIFICATION (qualification.py)                                       │
│ • Applies MEDDPICC framework to evaluate inbound lead text.                    │
│ • Extracts confirmed facts, evidence quotes, priority score, & missing gaps.   │
└────────────────────────────────────────┬────────────────────────────────────────┘
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ STAGE 2: COMPANY RESEARCH (research.py)                                         │
│ • Tavily Web Search: 4 targeted queries (Leadership, Capex/Opex, News, ESG).   │
│ • Gemini Synthesis: Grounded corporate intelligence with exact source URLs.     │
└────────────────────────────────────────┬────────────────────────────────────────┘
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ STAGE 3: CASE STUDY SELECTION (case_study.py)                                   │
│ • Tavily Search: FlytBase case studies, mining deployments, 24/7 site ops.     │
│ • Gemini Evaluation: Scores best fit collateral & audits partner relationships.  │
└────────────────────────────────────────┬────────────────────────────────────────┘
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ STAGE 4: PARTNER & GTM STRATEGY (partner.py)                                   │
│ • Tavily Search: LATAM/Chile partner footprint & reseller ecosystem audit.       │
│ • Motion Recommendation: Recommends Direct, Partner-Led, or Hybrid strategy.   │
└────────────────────────────────────────┬────────────────────────────────────────┘
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ STAGE 5: OUTREACH STRATEGY (outreach.py)                                        │
│ • Multi-Touch Sequence: 3 tailored emails to Rodrigo Castillo (SQM Head of Ops). │
│ • Targets high-priority MEDDPICC gaps, budget signals, & progression logic.     │
└────────────────────────────────────────┬────────────────────────────────────────┘
                                         │
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│ STAGE 6: AE HANDOFF BRIEF (handoff.py)                                         │
│ • Pure Zero-Hallucination Synthesis: 30-second skimmable memo for the AE.       │
│ • Exportable PDF Report Generation (`ReportLab`).                              │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### Stage Breakdowns

| Stage | Module | Key Operations | Output Schema |
| :--- | :--- | :--- | :--- |
| **Stage 1** | `stages/qualification.py` | MEDDPICC analysis over inbound email | `QualificationOutput` (Score, MEDDPICC fields, Missing Info) |
| **Stage 2** | `stages/research.py` | Tavily Web Search + Gemini Synthesis | `ResearchOutput` (Org Structure, Budget Signals, News, Sources) |
| **Stage 3** | `stages/case_study.py` | Search FlytBase collateral & relationship audit | `CaseStudyOutput` (Recommended Case Study, Relationship Audit) |
| **Stage 4** | `stages/partner.py` | Regional GTM footprint & partner ecosystem search | `PartnerOutput` (Direct / Partner-Led / Hybrid Motion, Reasoning) |
| **Stage 5** | `stages/outreach.py` | 3-Email personalized sequence drafting | `OutreachOutput` (Sequence Emails, MEDDPICC Gaps Targeted) |
| **Stage 6** | `stages/handoff.py` | Executive brief synthesis & PDF export | `HandoffOutput` (Buyer Context, Highlights, Actionable Next Steps) |

---

## 🛠️ Tech Stack

- **Core Web Application**: [Streamlit](https://streamlit.io/) (Python)
- **LLM Engine**: Google GenAI SDK (`google-genai`), using the `gemini-3.6-flash` model with structured JSON outputs (`response_mime_type="application/json"` & Pydantic schemas)
- **Web Search & Grounding**: [Tavily API](https://tavily.com/) (`tavily-python`) for real-time web intelligence
- **Data Validation & Type Safety**: [Pydantic v2](https://docs.pydantic.dev/)
- **Document Export**: [ReportLab](https://www.reportlab.com/) (`reportlab`) for in-memory PDF generation (`Submission_Report.pdf`)

---

## ⚙️ Assumptions & API Rate Limits

1. **Free Tier Gemini API Rate Limits**:
   - The application relies on the free tier of the Gemini API (`gemini-3.6-flash`).
   - Free tier quotas typically enforce rate limits around **15 RPM (Requests Per Minute)** and daily token allowances.
   - To account for these constraints, stage calls run sequentially, and each stage is isolated inside a `try...except` block. If rate limits or quota errors occur on a specific stage, the application captures the error gracefully within that stage's expander without halting or crashing the overall pipeline.

2. **Grounded Fact Extraction**:
   - Web search stages (Stages 2, 3, and 4) strictly enforce source citation requirements. If no information is found via search for a specific field, the agent returns `null` or explicitly notes limited coverage rather than hallucinating facts.

---

## 📁 Repository Structure

```text
flytbase-assignment/
├── app.py                      # Main Streamlit application entry point & UI
├── utils.py                    # API client helper functions (Gemini & Tavily)
├── requirements.txt            # Python dependencies
├── .streamlit/
│   └── secrets.toml.example    # API keys configuration template
├── stages/                     # Pipeline stage implementations
│   ├── __init__.py
│   ├── qualification.py        # Stage 1: MEDDPICC qualification
│   ├── research.py             # Stage 2: Tavily company research
│   ├── case_study.py          # Stage 3: Case study matching & audit
│   ├── partner.py              # Stage 4: Partner & GTM strategy
│   ├── outreach.py             # Stage 5: 3-Email sequence generation
│   └── handoff.py              # Stage 6: AE handoff brief synthesis
└── prompts/                    # System prompt templates per stage
    ├── qualification.txt
    ├── research.txt
    ├── case_study.txt
    ├── partner.txt
    ├── outreach.txt
    └── handoff.txt
```
