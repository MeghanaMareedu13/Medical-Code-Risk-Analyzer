# 🏥 Medical Code Risk Analyzer

## 🌟 What is this Project?
A **Pre-Submission Claim Denial Risk Predictor** built with Python and Streamlit. This tool analyzes medical claims against a comprehensive rule engine to predict whether a claim will be denied — **before it's submitted** to the payer. It's a downgraded, PHI-free replica of a production Revenue Cycle Management (RCM) tool used in the healthcare industry.

## 🎯 Purpose
In the US healthcare system, **claim denials cost providers an average of $25 per rework**. Catching coding errors, bundling conflicts, and missing authorizations *before* submission saves time, money, and accelerates revenue collection.

This project demonstrates:
- **Domain Expertise**: Understanding of ICD-10, CPT, HCPCS, CCI edits, and payer-specific LCD/NCD rules.
- **Rule-Based AI**: A transparent, explainable scoring engine (not a black-box ML model).
- **Real-World Architecture**: Separation of concerns between the analysis engine and the UI layer.

## 📈 Use & Advantages
### Use Cases:
- **Pre-Billing QA**: Coders use this before submitting claims to catch errors.
- **Training Tool**: New billing staff learn denial patterns interactively.
- **Audit Preparation**: Identify high-risk claims that need additional documentation.
- **Revenue Cycle Optimization**: Reduce denial rates and days in A/R.

### Key Advantages:
- **🔍 Explainable**: Every risk score comes with human-readable findings and specific recommendations.
- **⚡ Real-Time**: Instant analysis — no waiting for batch processes.
- **🏥 Domain-Accurate**: Rules based on actual CMS guidelines, CCI edits, and payer policies.
- **🔒 PHI-Free**: Operates on code-level data only. No patient information stored or required.

## 🛠️ How We Built This: Step-by-Step

### Phase 1: Domain Research
1. **CMS Guidelines**: Studied Medicare LCD/NCD restrictions and CCI bundling edit rules.
2. **Payer Policies**: Mapped denial triggers for Medicare, Medicaid, and Commercial payers.
3. **Code Relationships**: Built a medical necessity matrix linking ICD-10 diagnoses to CPT procedures.

### Phase 2: Engine Development (`analyzer/`)
1. **Data Layer (`code_database.py`)**: Created a synthetic reference database with ~30 ICD-10 codes, ~30 CPT codes, 15 modifiers, and payer-specific rule sets.
2. **Scoring Engine (`risk_engine.py`)**: Implemented 8 rule categories that produce weighted findings:
   | Rule | What It Checks |
   |------|---------------|
   | Code Validity | Are ICD-10/CPT codes recognized? |
   | Bundling (CCI) | Conflicting code pairs |
   | Medical Necessity | Does the diagnosis support the procedure? |
   | Modifier Usage | Correct application of modifiers 25, 59, etc. |
   | Frequency Limits | Duplicate or excessive billing |
   | Payer Rules | LCD restrictions, age limits |
   | Completeness | Missing NPI, date, diagnosis |
   | Authorization | Prior auth requirements |

3. **Risk Scoring**: Each rule returns a weighted impact score. The aggregate is adjusted by payer-specific modifier, then mapped to **Low (0–30)**, **Medium (31–60)**, **High (61–100)**.

### Phase 3: Dashboard (`app.py`)
Built a 4-tab Streamlit application with Plotly visualizations:
- **Single Claim Analyzer**: Input form → real-time risk gauge + findings
- **Batch Analysis**: JSON upload → risk distribution charts + CSV export
- **Code Reference**: Searchable ICD-10/CPT/modifier lookup tables
- **Analytics Dashboard**: Aggregated insights from batch runs

## 🏗️ Architecture Diagram
```mermaid
graph TD
    subgraph User_Interface
        UI[Streamlit Dashboard - 4 Tabs]
    end

    subgraph Risk_Engine
        INPUT[ClaimInput Model] --> ENGINE[Risk Engine]
        ENGINE --> R1[Code Validity]
        ENGINE --> R2[Bundling / CCI]
        ENGINE --> R3[Medical Necessity]
        ENGINE --> R4[Modifier Usage]
        ENGINE --> R5[Frequency Check]
        ENGINE --> R6[Payer Rules]
        ENGINE --> R7[Completeness]
        ENGINE --> R8[Authorization]
    end

    subgraph Data_Layer
        DB[(Code Database)]
        SAMPLE[Sample Claims JSON]
    end

    UI --> INPUT
    R1 & R2 & R3 & R4 & R5 & R6 & R7 & R8 --> ASSESS[RiskAssessment]
    ASSESS --> UI
    DB --> ENGINE
    SAMPLE --> UI
```

## 📋 Technical Breakdown
- **Language**: Python 3.10+
- **UI Framework**: Streamlit
- **Visualization**: Plotly (gauge charts, bar charts, pie charts, histograms)
- **Data Processing**: Pandas
- **Architecture**: Modular — engine is fully decoupled from UI
- **No ML Required**: Deterministic, rule-based scoring = 100% explainable results

## 🏃 How to Run & Verify
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch the dashboard
streamlit run app.py

# 3. Try a demo scenario
#    → Select a scenario from the sidebar dropdown
#    → Click "Analyze Claim Risk"
#    → Check the risk gauge and findings

# 4. Run batch analysis
#    → Go to "Batch Analysis" tab
#    → Click "Use Sample Dataset"
#    → View charts and download CSV
```

## ☁️ Deploying to Streamlit Cloud
1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io/).
3. Connect your repo and set the main file to `app.py`.
4. Your Medical Code Risk Analyzer is live!

---
*Created by Meghana Mareedu | Medical Code Risk Analyzer — Pre-Submission Denial Prediction*
