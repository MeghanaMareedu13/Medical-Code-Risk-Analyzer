"""
🏥 Medical Code Risk Analyzer — Streamlit Dashboard
Predicts claim denial risk before submission using rule-based analysis.
No PHI — synthetic data only.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import json
import os
from datetime import datetime

from analyzer import analyze_claim, ClaimInput, RiskAssessment
from analyzer.code_database import ICD10_CODES, CPT_CODES, MODIFIERS, PLACE_OF_SERVICE

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG & THEME
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Medical Code Risk Analyzer",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for premium look
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .stApp {
        font-family: 'Inter', sans-serif;
    }

    .main-header {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        color: white;
        box-shadow: 0 8px 32px rgba(48, 43, 99, 0.3);
    }
    .main-header h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.85;
        font-size: 1rem;
        font-weight: 300;
    }

    .risk-badge {
        display: inline-block;
        padding: 6px 18px;
        border-radius: 24px;
        font-weight: 600;
        font-size: 0.95rem;
        letter-spacing: 0.5px;
    }
    .risk-high {
        background: linear-gradient(135deg, #ff4444, #cc0000);
        color: white;
        box-shadow: 0 4px 15px rgba(255, 68, 68, 0.4);
    }
    .risk-medium {
        background: linear-gradient(135deg, #ffbb33, #ff8800);
        color: white;
        box-shadow: 0 4px 15px rgba(255, 187, 51, 0.4);
    }
    .risk-low {
        background: linear-gradient(135deg, #00C851, #007E33);
        color: white;
        box-shadow: 0 4px 15px rgba(0, 200, 81, 0.4);
    }

    .finding-card {
        border-left: 4px solid;
        padding: 1rem 1.2rem;
        margin-bottom: 0.75rem;
        border-radius: 0 10px 10px 0;
        background: rgba(255,255,255,0.04);
    }
    .finding-high { border-color: #ff4444; background: rgba(255, 68, 68, 0.06); }
    .finding-medium { border-color: #ffbb33; background: rgba(255, 187, 51, 0.06); }
    .finding-low { border-color: #00C851; background: rgba(0, 200, 81, 0.06); }

    .metric-card {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.08), rgba(139, 92, 246, 0.08));
        border: 1px solid rgba(99, 102, 241, 0.15);
        padding: 1.25rem;
        border-radius: 12px;
        text-align: center;
    }
    .metric-card h3 {
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
        color: #818cf8;
    }
    .metric-card p {
        margin: 0.25rem 0 0 0;
        font-size: 0.85rem;
        opacity: 0.7;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        font-weight: 500;
    }

    div[data-testid="stExpander"] {
        border: 1px solid rgba(99, 102, 241, 0.15);
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────
def load_sample_claims():
    """Load sample claims from JSON file."""
    data_path = os.path.join(os.path.dirname(__file__), "data", "sample_claims.json")
    with open(data_path, "r") as f:
        return json.load(f)


def create_risk_gauge(score: int, risk_level: str):
    """Create a Plotly gauge chart for risk score visualization."""
    color_map = {"LOW": "#00C851", "MEDIUM": "#ffbb33", "HIGH": "#ff4444"}
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        number={"suffix": "/100", "font": {"size": 42, "color": "white"}},
        title={"text": f"Denial Risk Score", "font": {"size": 16, "color": "rgba(255,255,255,0.7)"}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "rgba(255,255,255,0.3)",
                     "tickfont": {"color": "rgba(255,255,255,0.5)"}},
            "bar": {"color": color_map.get(risk_level, "#ffbb33"), "thickness": 0.8},
            "bgcolor": "rgba(255,255,255,0.05)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 30], "color": "rgba(0, 200, 81, 0.15)"},
                {"range": [30, 60], "color": "rgba(255, 187, 51, 0.15)"},
                {"range": [60, 100], "color": "rgba(255, 68, 68, 0.15)"},
            ],
            "threshold": {
                "line": {"color": "white", "width": 3},
                "thickness": 0.8,
                "value": score,
            },
        },
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "white"},
        height=280,
        margin=dict(l=30, r=30, t=60, b=20),
    )
    return fig


def render_risk_badge(risk_level: str) -> str:
    """Return HTML for a risk badge."""
    css_class = f"risk-{risk_level.lower()}"
    emoji = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}.get(risk_level, "⚪")
    return f'<span class="risk-badge {css_class}">{emoji} {risk_level} RISK</span>'


def render_finding_card(finding) -> str:
    """Return HTML for a single finding card."""
    css_class = f"finding-{finding.severity.lower()}"
    icon = {"HIGH": "🚨", "MEDIUM": "⚠️", "LOW": "💡"}.get(finding.severity, "ℹ️")
    return f"""
    <div class="finding-card {css_class}">
        <strong>{icon} {finding.rule_name}</strong> &nbsp;
        <span class="risk-badge risk-{finding.severity.lower()}" style="font-size:0.75rem; padding:3px 10px;">{finding.severity}</span>
        <br><small style="opacity:0.7;">Category: {finding.category} · Impact: +{finding.score_impact} pts</small>
        <p style="margin:0.5rem 0 0.25rem 0;">{finding.description}</p>
        <p style="margin:0; color: #818cf8;"><strong>Recommendation:</strong> {finding.recommendation}</p>
    </div>
    """


def build_claim_from_form(dx_codes, cpt_codes, modifiers, payer, npi, age, dos, pos, amount, claim_id=""):
    """Build a ClaimInput from form values."""
    return ClaimInput(
        diagnosis_codes=[c.strip() for c in dx_codes.split(",") if c.strip()],
        procedure_codes=[c.strip() for c in cpt_codes.split(",") if c.strip()],
        modifiers=[m.strip() for m in modifiers.split(",") if m.strip()] if modifiers else [],
        payer_type=payer,
        provider_npi=npi,
        patient_age=age if age > 0 else None,
        date_of_service=dos,
        place_of_service=pos,
        claim_amount=amount,
        claim_id=claim_id,
    )


# ─────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🏥 Medical Code Risk Analyzer</h1>
    <p>Pre-submission claim denial risk prediction · Rule-based engine · No PHI</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# SIDEBAR — Demo Scenarios
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚡ Quick Demo Scenarios")
    st.caption("Select a pre-built claim to auto-populate the analyzer.")

    sample_claims = load_sample_claims()
    scenario_names = ["— Select a scenario —"] + [c["name"] for c in sample_claims]
    selected_scenario = st.selectbox("Load Scenario", scenario_names, label_visibility="collapsed")

    if selected_scenario != "— Select a scenario —":
        selected_claim = next(c for c in sample_claims if c["name"] == selected_scenario)
        st.session_state["demo_claim"] = selected_claim
        st.markdown(f"*{selected_claim['description']}*")

    st.divider()
    st.markdown("### 📖 About")
    st.markdown("""
    This tool analyzes medical claims **before submission** to predict denial risk.

    **Rule categories:**
    - 🔍 Code Validity
    - 🔗 Bundling Conflicts (CCI)
    - 🏥 Medical Necessity
    - 🏷️ Modifier Usage
    - 📊 Frequency Limits
    - 💰 Payer-Specific Rules
    - 📋 Missing Information
    - 🔐 Prior Authorization

    **Risk Levels:**
    - 🟢 **Low** (0–30): Safe to submit
    - 🟡 **Medium** (31–60): Review recommended
    - 🔴 **High** (61–100): Likely denial
    """)
    st.divider()
    st.caption("Built by Meghana Mareedu · No PHI · Synthetic Data Only")


# ─────────────────────────────────────────────────────────────
# MAIN TABS
# ─────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 Single Claim Analyzer",
    "📊 Batch Analysis",
    "📚 Code Reference",
    "📈 Analytics Dashboard",
])


# ═══════════════════════════════════════════════════════════
# TAB 1: SINGLE CLAIM ANALYZER
# ═══════════════════════════════════════════════════════════
with tab1:
    st.markdown("#### Enter Claim Details")

    # Pre-populate from demo scenario if selected
    demo = st.session_state.get("demo_claim", {})

    col1, col2 = st.columns(2)
    with col1:
        dx_input = st.text_input(
            "🩺 Diagnosis Codes (ICD-10)",
            value=", ".join(demo.get("diagnosis_codes", [])),
            placeholder="E11.9, I10",
            help="Comma-separated ICD-10 codes"
        )
        cpt_input = st.text_input(
            "💉 Procedure Codes (CPT)",
            value=", ".join(demo.get("procedure_codes", [])),
            placeholder="99213, 93000",
            help="Comma-separated CPT codes"
        )
        modifier_input = st.text_input(
            "🏷️ Modifiers",
            value=", ".join(demo.get("modifiers", [])),
            placeholder="25, 59",
            help="Comma-separated modifier codes (optional)"
        )

    with col2:
        payer_input = st.selectbox(
            "🏦 Payer Type",
            ["Commercial", "Medicare", "Medicaid"],
            index=["Commercial", "Medicare", "Medicaid"].index(demo.get("payer_type", "Commercial"))
        )
        npi_input = st.text_input(
            "👨‍⚕️ Provider NPI",
            value=demo.get("provider_npi", ""),
            placeholder="1234567890"
        )
        age_input = st.number_input(
            "📅 Patient Age",
            min_value=0, max_value=120,
            value=demo.get("patient_age", 0) or 0
        )

    col3, col4, col5 = st.columns(3)
    with col3:
        dos_input = st.text_input(
            "📆 Date of Service",
            value=demo.get("date_of_service", ""),
            placeholder="2026-02-15"
        )
    with col4:
        pos_options = [f"{k} — {v}" for k, v in PLACE_OF_SERVICE.items()]
        default_pos = demo.get("place_of_service", "11")
        pos_index = list(PLACE_OF_SERVICE.keys()).index(default_pos) if default_pos in PLACE_OF_SERVICE else 0
        pos_input = st.selectbox("📍 Place of Service", pos_options, index=pos_index)
        pos_code = pos_input.split(" — ")[0]
    with col5:
        amount_input = st.number_input(
            "💲 Claim Amount",
            min_value=0.0,
            value=float(demo.get("claim_amount", 0.0)),
            step=10.0
        )

    st.markdown("")
    analyze_btn = st.button("🚀 **Analyze Claim Risk**", type="primary", use_container_width=True)

    if analyze_btn:
        if not dx_input.strip() and not cpt_input.strip():
            st.warning("⚠️ Please enter at least one diagnosis or procedure code.")
        else:
            claim = build_claim_from_form(
                dx_input, cpt_input, modifier_input,
                payer_input, npi_input, age_input,
                dos_input, pos_code, amount_input
            )
            result = analyze_claim(claim)

            # Store result for analytics
            if "analysis_history" not in st.session_state:
                st.session_state["analysis_history"] = []
            st.session_state["analysis_history"].append(result)

            st.markdown("---")

            # Results header
            res_col1, res_col2 = st.columns([1, 2])
            with res_col1:
                st.plotly_chart(create_risk_gauge(result.overall_score, result.risk_level), use_container_width=True)

            with res_col2:
                st.markdown(f"### {render_risk_badge(result.risk_level)}", unsafe_allow_html=True)
                st.markdown(f"**Score: {result.overall_score}/100** · Analyzed at {result.analyzed_at}")

                # Summary metrics
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Total Findings", result.total_findings)
                m2.metric("🔴 High", result.high_findings)
                m3.metric("🟡 Medium", result.medium_findings)
                m4.metric("🟢 Low", result.low_findings)

            # Findings
            if result.findings:
                st.markdown("#### 📋 Detailed Findings")
                # Sort: HIGH first, then MEDIUM, then LOW
                severity_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
                sorted_findings = sorted(result.findings, key=lambda f: severity_order.get(f.severity, 3))

                for finding in sorted_findings:
                    st.markdown(render_finding_card(finding), unsafe_allow_html=True)
            else:
                st.success("✅ **No risk factors detected!** This claim appears clean and ready for submission.")


# ═══════════════════════════════════════════════════════════
# TAB 2: BATCH ANALYSIS
# ═══════════════════════════════════════════════════════════
with tab2:
    st.markdown("#### 📊 Batch Claim Analysis")
    st.caption("Upload a JSON file of claims or use the built-in sample dataset.")

    batch_col1, batch_col2 = st.columns([2, 1])
    with batch_col1:
        uploaded_file = st.file_uploader("Upload Claims JSON", type=["json"])
    with batch_col2:
        use_sample = st.button("📦 Use Sample Dataset (15 claims)", use_container_width=True)

    claims_data = None
    if uploaded_file:
        claims_data = json.load(uploaded_file)
    elif use_sample:
        claims_data = load_sample_claims()

    if claims_data:
        st.markdown("---")
        results = []
        progress = st.progress(0, text="Analyzing claims...")

        for i, claim_dict in enumerate(claims_data):
            claim = ClaimInput(
                diagnosis_codes=claim_dict.get("diagnosis_codes", []),
                procedure_codes=claim_dict.get("procedure_codes", []),
                modifiers=claim_dict.get("modifiers", []),
                payer_type=claim_dict.get("payer_type", "Commercial"),
                provider_npi=claim_dict.get("provider_npi", ""),
                patient_age=claim_dict.get("patient_age"),
                date_of_service=claim_dict.get("date_of_service", ""),
                place_of_service=claim_dict.get("place_of_service", "11"),
                claim_amount=claim_dict.get("claim_amount", 0.0),
                claim_id=claim_dict.get("claim_id", f"CLM-{i+1:03d}"),
            )
            assessment = analyze_claim(claim)
            results.append({
                "Claim ID": assessment.claim_id,
                "Name": claim_dict.get("name", ""),
                "Risk Score": assessment.overall_score,
                "Risk Level": assessment.risk_level,
                "Findings": assessment.total_findings,
                "High": assessment.high_findings,
                "Medium": assessment.medium_findings,
                "Low": assessment.low_findings,
                "Payer": claim.payer_type,
                "Amount": f"${claim.claim_amount:,.2f}",
            })
            progress.progress((i + 1) / len(claims_data), text=f"Analyzing claim {i+1}/{len(claims_data)}...")

        progress.empty()
        df = pd.DataFrame(results)

        # Store batch results for analytics
        st.session_state["batch_results"] = df

        # Summary metrics
        st.markdown("#### 📊 Batch Summary")
        bc1, bc2, bc3, bc4 = st.columns(4)
        bc1.markdown(f"""<div class="metric-card"><h3>{len(df)}</h3><p>Total Claims</p></div>""", unsafe_allow_html=True)
        high_count = len(df[df["Risk Level"] == "HIGH"])
        bc2.markdown(f"""<div class="metric-card"><h3 style="color:#ff4444">{high_count}</h3><p>🔴 High Risk</p></div>""", unsafe_allow_html=True)
        med_count = len(df[df["Risk Level"] == "MEDIUM"])
        bc3.markdown(f"""<div class="metric-card"><h3 style="color:#ffbb33">{med_count}</h3><p>🟡 Medium Risk</p></div>""", unsafe_allow_html=True)
        low_count = len(df[df["Risk Level"] == "LOW"])
        bc4.markdown(f"""<div class="metric-card"><h3 style="color:#00C851">{low_count}</h3><p>🟢 Low Risk</p></div>""", unsafe_allow_html=True)

        # Risk Distribution Chart
        st.markdown("")
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            fig_dist = px.pie(
                df, names="Risk Level",
                color="Risk Level",
                color_discrete_map={"HIGH": "#ff4444", "MEDIUM": "#ffbb33", "LOW": "#00C851"},
                title="Risk Distribution",
                hole=0.4,
            )
            fig_dist.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "white"},
                height=350,
            )
            st.plotly_chart(fig_dist, use_container_width=True)

        with chart_col2:
            fig_bar = px.bar(
                df.sort_values("Risk Score", ascending=True),
                x="Risk Score", y="Claim ID",
                color="Risk Level",
                color_discrete_map={"HIGH": "#ff4444", "MEDIUM": "#ffbb33", "LOW": "#00C851"},
                orientation="h",
                title="Risk Scores by Claim",
            )
            fig_bar.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "white"},
                height=350,
                yaxis={"categoryorder": "total ascending"},
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        # Detailed table
        st.markdown("#### 📋 Detailed Results")

        def highlight_risk(val):
            if val == "HIGH":
                return "background-color: rgba(255, 68, 68, 0.3); color: #ff6666; font-weight: 600"
            elif val == "MEDIUM":
                return "background-color: rgba(255, 187, 51, 0.3); color: #ffcc66; font-weight: 600"
            elif val == "LOW":
                return "background-color: rgba(0, 200, 81, 0.3); color: #66ff99; font-weight: 600"
            return ""

        styled_df = df.style.applymap(highlight_risk, subset=["Risk Level"])
        st.dataframe(styled_df, use_container_width=True, height=400)

        # Download
        csv = df.to_csv(index=False)
        st.download_button(
            "📥 Download Results as CSV",
            csv, "risk_analysis_results.csv", "text/csv",
            use_container_width=True
        )


# ═══════════════════════════════════════════════════════════
# TAB 3: CODE REFERENCE
# ═══════════════════════════════════════════════════════════
with tab3:
    st.markdown("#### 📚 Medical Code Reference Library")

    ref_tab1, ref_tab2, ref_tab3 = st.tabs(["ICD-10 Diagnosis Codes", "CPT Procedure Codes", "Modifiers"])

    with ref_tab1:
        search_icd = st.text_input("🔎 Search ICD-10 codes", placeholder="Search by code or description...", key="icd_search")

        icd_data = []
        for code, info in ICD10_CODES.items():
            if search_icd:
                if search_icd.lower() not in code.lower() and search_icd.lower() not in info["description"].lower():
                    continue
            icd_data.append({
                "Code": code,
                "Description": info["description"],
                "Category": info["category"],
                "Risk Weight": info["risk_weight"],
                "Chronic": "✅" if info["chronic"] else "—",
            })

        if icd_data:
            st.dataframe(pd.DataFrame(icd_data), use_container_width=True, height=500)
        else:
            st.info("No matching ICD-10 codes found.")

    with ref_tab2:
        search_cpt = st.text_input("🔎 Search CPT codes", placeholder="Search by code or description...", key="cpt_search")

        cpt_data = []
        for code, info in CPT_CODES.items():
            if search_cpt:
                if search_cpt.lower() not in code.lower() and search_cpt.lower() not in info["description"].lower():
                    continue
            cpt_data.append({
                "Code": code,
                "Description": info["description"],
                "Category": info["category"],
                "Typical Allowed ($)": f"${info['typical_allowed']:,.2f}",
                "Risk Weight": info["risk_weight"],
                "Auth Required": "🔐" if info["requires_auth"] else "—",
            })

        if cpt_data:
            st.dataframe(pd.DataFrame(cpt_data), use_container_width=True, height=500)
        else:
            st.info("No matching CPT codes found.")

    with ref_tab3:
        mod_data = []
        for code, info in MODIFIERS.items():
            mod_data.append({
                "Modifier": code,
                "Description": info["description"],
                "Requires E/M": "✅" if info["requires_em"] else "—",
                "Risk Weight": info["risk_weight"],
            })
        st.dataframe(pd.DataFrame(mod_data), use_container_width=True, height=400)


# ═══════════════════════════════════════════════════════════
# TAB 4: ANALYTICS DASHBOARD
# ═══════════════════════════════════════════════════════════
with tab4:
    st.markdown("#### 📈 Analytics Dashboard")
    st.caption("Aggregated insights from batch analysis results.")

    batch_df = st.session_state.get("batch_results")

    if batch_df is not None and not batch_df.empty:
        # Top metrics row
        a1, a2, a3, a4 = st.columns(4)
        avg_score = batch_df["Risk Score"].mean()
        denial_rate = len(batch_df[batch_df["Risk Level"] == "HIGH"]) / len(batch_df) * 100

        a1.markdown(f"""<div class="metric-card"><h3>{avg_score:.1f}</h3><p>Avg Risk Score</p></div>""", unsafe_allow_html=True)
        a2.markdown(f"""<div class="metric-card"><h3 style="color:#ff4444">{denial_rate:.0f}%</h3><p>High-Risk Rate</p></div>""", unsafe_allow_html=True)
        total_findings = batch_df["Findings"].sum()
        a3.markdown(f"""<div class="metric-card"><h3>{total_findings}</h3><p>Total Findings</p></div>""", unsafe_allow_html=True)
        clean_claims = len(batch_df[batch_df["Risk Level"] == "LOW"])
        a4.markdown(f"""<div class="metric-card"><h3 style="color:#00C851">{clean_claims}</h3><p>Clean Claims</p></div>""", unsafe_allow_html=True)

        st.markdown("")
        ana_col1, ana_col2 = st.columns(2)

        with ana_col1:
            # Score distribution histogram
            fig_hist = px.histogram(
                batch_df, x="Risk Score",
                nbins=10,
                color_discrete_sequence=["#818cf8"],
                title="Risk Score Distribution",
            )
            fig_hist.add_vrect(x0=0, x1=30, fillcolor="rgba(0,200,81,0.1)", line_width=0, annotation_text="Low", annotation_position="top left")
            fig_hist.add_vrect(x0=30, x1=60, fillcolor="rgba(255,187,51,0.1)", line_width=0, annotation_text="Medium")
            fig_hist.add_vrect(x0=60, x1=100, fillcolor="rgba(255,68,68,0.1)", line_width=0, annotation_text="High", annotation_position="top right")
            fig_hist.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "white"},
                height=350,
            )
            st.plotly_chart(fig_hist, use_container_width=True)

        with ana_col2:
            # Risk by payer type
            payer_risk = batch_df.groupby("Payer")["Risk Score"].mean().reset_index()
            fig_payer = px.bar(
                payer_risk, x="Payer", y="Risk Score",
                color="Payer",
                color_discrete_sequence=["#818cf8", "#a78bfa", "#c4b5fd"],
                title="Average Risk Score by Payer",
            )
            fig_payer.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "white"},
                height=350,
                showlegend=False,
            )
            st.plotly_chart(fig_payer, use_container_width=True)

        # Findings breakdown
        st.markdown("#### 🔍 Findings Breakdown")
        fig_findings = go.Figure(data=[
            go.Bar(name="🔴 High", x=batch_df["Claim ID"], y=batch_df["High"], marker_color="#ff4444"),
            go.Bar(name="🟡 Medium", x=batch_df["Claim ID"], y=batch_df["Medium"], marker_color="#ffbb33"),
            go.Bar(name="🟢 Low", x=batch_df["Claim ID"], y=batch_df["Low"], marker_color="#00C851"),
        ])
        fig_findings.update_layout(
            barmode="stack",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font={"color": "white"},
            height=350,
            title="Findings by Severity per Claim",
            xaxis_tickangle=-45,
        )
        st.plotly_chart(fig_findings, use_container_width=True)

    else:
        st.info("📊 Run a **Batch Analysis** first (Tab 2) to populate this dashboard with aggregated insights.")
        st.markdown("""
        **What you'll see here:**
        - Average risk score across all analyzed claims
        - High-risk rate percentage
        - Score distribution histogram with risk zones
        - Risk comparison by payer type
        - Stacked findings breakdown per claim
        """)
