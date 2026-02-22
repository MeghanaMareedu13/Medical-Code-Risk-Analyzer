# 🏥 Medical Code Risk Analyzer — Interview Overview

## 🎯 Project Summary
A pre-submission claim denial risk predictor that analyzes medical claims against 8 rule categories and returns a scored risk assessment (Low/Medium/High) with explainable findings and actionable recommendations. Built with Python, Streamlit, and Plotly. No PHI.

---

## 💡 Key Interview Q&A

### Q1: What problem does this solve?
**A:** Claim denials cost healthcare providers billions annually. The average rework cost per denied claim is $25+. This tool catches coding errors, bundling conflicts, missing authorizations, and payer-specific issues **before** the claim is submitted — reducing denial rates and accelerating revenue collection.

### Q2: Why did you choose a rule-based approach over machine learning?
**A:** Three reasons:
1. **Explainability**: Healthcare compliance requires knowing *why* something was flagged. ML gives probabilities; rules give specific reasons and fix recommendations.
2. **Determinism**: The same claim always produces the same result — critical for audit trails.
3. **No training data needed**: Real claim data is PHI-protected. Rules can be built from publicly available CMS guidelines, CCI edit tables, and payer policies.

### Q3: Walk me through how the risk scoring works.
**A:**
1. A `ClaimInput` (diagnosis codes, procedure codes, modifiers, payer, NPI, etc.) is passed to the `analyze_claim()` function.
2. The engine runs 8 independent rule checks (validity, bundling, medical necessity, modifiers, frequency, payer rules, completeness, authorization).
3. Each triggered rule produces a `RiskFinding` with a weighted `score_impact` (0–20 points per finding).
4. All impacts are summed, then multiplied by a payer-specific modifier (e.g., Medicare = 1.2x, Medicaid = 1.3x).
5. The final score is mapped to: **Low (0–30)**, **Medium (31–60)**, **High (61–100)**.

### Q4: What are CCI (Correct Coding Initiative) edits?
**A:** CCI edits are code-pair rules published by CMS that define which CPT codes cannot be billed together. For example, you can't bill two E/M codes (99213 and 99214) on the same date of service. Some conflicts can be overridden with modifiers (like modifier 59 for distinct procedures); others are hard denials.

### Q5: Explain modifier 25 and why it causes denials.
**A:** Modifier 25 is appended to an E/M code to indicate a "significant, separately identifiable" evaluation alongside a procedure. It's the most audited modifier in healthcare. Denials happen when:
- The modifier is used without a separate procedure on the claim.
- Documentation doesn't support that the E/M was truly distinct from the pre/post-procedure work.
- It's applied to minor procedures where the E/M isn't warranted.

### Q6: How does the payer-specific logic work?
**A:** Each payer (Medicare, Medicaid, Commercial) has a configuration dictionary containing:
- **Auth-required CPTs**: Procedures needing prior authorization from that payer.
- **Frequency limits**: How often a procedure can be billed (e.g., A1c every 3 months for Medicare).
- **Age restrictions**: Minimum age for coverage (e.g., screening mammography age 40+ for Medicare).
- **LCD restrictions**: Local Coverage Determinations requiring specific documentation (e.g., 6 weeks of conservative therapy before MRI approval).
- **Denial rate modifier**: A multiplier reflecting the payer's overall strictness.

### Q7: How would you scale this to a production system?
**A:** Several enhancements:
1. **CCI Edit Database**: Import the full CMS NCCI PTP edit file (~200K code pairs) instead of manual rules.
2. **NLP Documentation Review**: Use LLMs to validate clinical documentation supports the codes.
3. **Historical Learning**: Train an ML model on actual denial outcomes as a secondary scoring layer alongside rules.
4. **API Layer**: Wrap the engine in FastAPI for integration with EHR/PM systems via HL7 FHIR.
5. **Real-time Edits**: Hook into the billing workflow so edits fire at the coding stage, not at submission.

### Q8: What's the difference between this and a claims scrubber?
**A:** A claims scrubber is purely syntactic — it checks formatting, required fields, and valid code ranges. This tool goes deeper into **semantic analysis**: Is the diagnosis medically reasonable for the procedure? Does the payer cover this combination? Is prior auth required? It's the difference between spell-check and content review.

---

## 🏗️ Architecture Decisions

| Decision | Rationale |
|----------|-----------|
| **Dataclasses over Pydantic** | Simpler dependency footprint; no need for API serialization |
| **Dictionary-based code DB** | O(1) lookups for code validation; easy to extend |
| **Separate findings per rule** | Each rule is independently testable and configurable |
| **Payer modifier multiplier** | Simple way to model that Medicare/Medicaid are stricter than commercial |
| **Streamlit over Flask/React** | Rapid prototyping; data-centric UI; built-in widgets for forms |

## 📊 Healthcare Domain Knowledge Demonstrated
- ICD-10-CM diagnosis code structure and categories
- CPT procedure code hierarchy (E/M, Surgery, Lab, Imaging)
- CMS CCI bundling edit logic
- Modifier semantics (25, 59, XE/XS/XP/XU, 76/77)
- Medical necessity linking (Dx → CPT)
- Payer authorization workflows
- Revenue Cycle Management terminology (A/R, denial rework, scrubbing)
- HIPAA PHI awareness and de-identification strategy

---
*Prepared by Meghana Mareedu*
