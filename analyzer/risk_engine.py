"""
Risk Analysis Engine
Evaluates medical claims against configurable rules and returns
a scored risk assessment with actionable findings.
"""

from typing import List
from .models import ClaimInput, RiskFinding, RiskAssessment
from .code_database import (
    ICD10_CODES, CPT_CODES, MODIFIERS,
    BUNDLING_CONFLICTS, MEDICAL_NECESSITY, PAYER_RULES,
)


def analyze_claim(claim: ClaimInput) -> RiskAssessment:
    """
    Main entry point — analyzes a single claim and returns a RiskAssessment.
    Runs all rule checks and aggregates findings into a final score.
    """
    findings: List[RiskFinding] = []

    # Run all rule checks
    findings.extend(_check_code_validity(claim))
    findings.extend(_check_bundling_conflicts(claim))
    findings.extend(_check_medical_necessity(claim))
    findings.extend(_check_modifier_usage(claim))
    findings.extend(_check_frequency_and_duplicates(claim))
    findings.extend(_check_payer_rules(claim))
    findings.extend(_check_missing_information(claim))
    findings.extend(_check_authorization(claim))

    # Calculate aggregate score
    raw_score = sum(f.score_impact for f in findings)

    # Apply payer modifier
    payer_config = PAYER_RULES.get(claim.payer_type, PAYER_RULES["Commercial"])
    adjusted_score = int(raw_score * payer_config.get("denial_rate_modifier", 1.0))
    final_score = min(adjusted_score, 100)  # Cap at 100

    # Determine risk level
    if final_score <= 30:
        risk_level = "LOW"
    elif final_score <= 60:
        risk_level = "MEDIUM"
    else:
        risk_level = "HIGH"

    return RiskAssessment(
        overall_score=final_score,
        risk_level=risk_level,
        findings=findings,
        claim_id=claim.claim_id,
    )


# ─────────────────────────────────────────────────────────────
# RULE 1: CODE VALIDITY
# ─────────────────────────────────────────────────────────────
def _check_code_validity(claim: ClaimInput) -> List[RiskFinding]:
    """Check if all submitted codes are recognized."""
    findings = []

    for dx in claim.diagnosis_codes:
        if dx and dx not in ICD10_CODES:
            findings.append(RiskFinding(
                rule_name="Unrecognized ICD-10 Code",
                severity="HIGH",
                category="Coding",
                description=f"Diagnosis code '{dx}' is not found in the reference database. Unrecognized codes are a leading cause of claim denials.",
                recommendation=f"Verify code '{dx}' against the current ICD-10-CM code set. Check for typos or outdated codes.",
                score_impact=15,
            ))

    for cpt in claim.procedure_codes:
        if cpt and cpt not in CPT_CODES:
            findings.append(RiskFinding(
                rule_name="Unrecognized CPT Code",
                severity="HIGH",
                category="Coding",
                description=f"Procedure code '{cpt}' is not found in the reference database.",
                recommendation=f"Verify code '{cpt}' against the current CPT code set. Ensure the code is active and correctly entered.",
                score_impact=15,
            ))

    for mod in claim.modifiers:
        if mod and mod not in MODIFIERS:
            findings.append(RiskFinding(
                rule_name="Unrecognized Modifier",
                severity="MEDIUM",
                category="Coding",
                description=f"Modifier '{mod}' is not recognized.",
                recommendation=f"Verify modifier '{mod}' is valid and applicable to the procedure code.",
                score_impact=8,
            ))

    return findings


# ─────────────────────────────────────────────────────────────
# RULE 2: BUNDLING CONFLICTS (CCI EDITS)
# ─────────────────────────────────────────────────────────────
def _check_bundling_conflicts(claim: ClaimInput) -> List[RiskFinding]:
    """Check for code pairs that should not be billed together."""
    findings = []
    cpt_set = set(claim.procedure_codes)
    modifier_set = set(claim.modifiers)

    for conflict in BUNDLING_CONFLICTS:
        if conflict["code1"] in cpt_set and conflict["code2"] in cpt_set:
            # Check if a separating modifier is present and allowed
            has_separator = bool(modifier_set & {"59", "XE", "XS", "XP", "XU", "25"})

            if conflict["allow_modifier"] and has_separator:
                # Modifier present — low risk but flag for documentation
                findings.append(RiskFinding(
                    rule_name="Bundling Conflict (Modifier Present)",
                    severity="LOW",
                    category="Coding",
                    description=f"Codes {conflict['code1']} and {conflict['code2']} have a bundling edit. A separating modifier is present, but documentation must support distinct services. Reason: {conflict['reason']}.",
                    recommendation="Ensure documentation clearly supports that the services were distinct and separately identifiable.",
                    score_impact=5,
                ))
            elif conflict["allow_modifier"] and not has_separator:
                # Modifier missing — medium risk
                findings.append(RiskFinding(
                    rule_name="Bundling Conflict — Missing Modifier",
                    severity="MEDIUM",
                    category="Coding",
                    description=f"Codes {conflict['code1']} and {conflict['code2']} conflict: {conflict['reason']}. No separating modifier (59/XE/XS/25) was found on the claim.",
                    recommendation="Add an appropriate modifier (e.g., modifier 25 for E/M, or modifier 59/X{EPSU} for distinct procedures) and document the medical necessity.",
                    score_impact=12,
                ))
            else:
                # No modifier allowed — hard deny
                findings.append(RiskFinding(
                    rule_name="Bundling Conflict — Cannot Override",
                    severity="HIGH",
                    category="Coding",
                    description=f"Codes {conflict['code1']} and {conflict['code2']} cannot be billed together: {conflict['reason']}. This conflict cannot be overridden with a modifier.",
                    recommendation="Remove one of the conflicting codes. Bill only the higher-valued service or the code that best represents the work performed.",
                    score_impact=20,
                ))

    return findings


# ─────────────────────────────────────────────────────────────
# RULE 3: MEDICAL NECESSITY
# ─────────────────────────────────────────────────────────────
def _check_medical_necessity(claim: ClaimInput) -> List[RiskFinding]:
    """Check if diagnosis codes support the procedures ordered."""
    findings = []
    dx_set = set(claim.diagnosis_codes)

    for cpt in claim.procedure_codes:
        if cpt in MEDICAL_NECESSITY:
            rule = MEDICAL_NECESSITY[cpt]
            valid_dx = set(rule["valid_dx"])

            if not dx_set & valid_dx:
                cpt_desc = CPT_CODES.get(cpt, {}).get("description", cpt)
                findings.append(RiskFinding(
                    rule_name="Medical Necessity Mismatch",
                    severity="HIGH",
                    category="Medical Necessity",
                    description=f"Procedure '{cpt}' ({cpt_desc}) does not have a supporting diagnosis. {rule['reason']}. Submitted diagnoses: {', '.join(claim.diagnosis_codes)}.",
                    recommendation=f"Add a supporting diagnosis code (e.g., {', '.join(rule['valid_dx'][:3])}) or provide additional documentation for medical necessity.",
                    score_impact=18,
                ))

    return findings


# ─────────────────────────────────────────────────────────────
# RULE 4: MODIFIER USAGE
# ─────────────────────────────────────────────────────────────
def _check_modifier_usage(claim: ClaimInput) -> List[RiskFinding]:
    """Check for incorrect modifier usage patterns."""
    findings = []
    cpt_set = set(claim.procedure_codes)
    em_codes = {c for c in cpt_set if c in CPT_CODES and CPT_CODES[c]["category"] == "E/M"}

    for mod in claim.modifiers:
        if mod in MODIFIERS and MODIFIERS[mod].get("requires_em", False):
            if not em_codes:
                findings.append(RiskFinding(
                    rule_name="Modifier Requires E/M Code",
                    severity="MEDIUM",
                    category="Coding",
                    description=f"Modifier '{mod}' ({MODIFIERS[mod]['description']}) is typically used with an E/M (Evaluation & Management) code, but no E/M code is present on this claim.",
                    recommendation="Add the appropriate E/M code or remove the modifier if not applicable.",
                    score_impact=10,
                ))

    # Check for modifier 25 without a separate procedure
    if "25" in claim.modifiers:
        non_em_codes = {c for c in cpt_set if c in CPT_CODES and CPT_CODES[c]["category"] != "E/M"}
        if not non_em_codes:
            findings.append(RiskFinding(
                rule_name="Modifier 25 Without Separate Procedure",
                severity="MEDIUM",
                category="Coding",
                description="Modifier 25 indicates a significant, separately identifiable E/M service alongside a procedure, but no non-E/M procedure code is present.",
                recommendation="Remove modifier 25 if there is no separate procedure, or add the procedure code that was performed.",
                score_impact=10,
            ))

    # Check for conflicting laterality modifiers
    if "LT" in claim.modifiers and "RT" in claim.modifiers and "50" in claim.modifiers:
        findings.append(RiskFinding(
            rule_name="Conflicting Laterality Modifiers",
            severity="MEDIUM",
            category="Coding",
            description="Claim has both laterality modifiers (LT, RT) AND bilateral modifier (50). Use either LT/RT on separate lines or modifier 50, not both.",
            recommendation="Use modifier 50 for bilateral procedures, OR report the procedure twice with LT and RT modifiers on separate claim lines.",
            score_impact=8,
        ))

    return findings


# ─────────────────────────────────────────────────────────────
# RULE 5: FREQUENCY & DUPLICATES
# ─────────────────────────────────────────────────────────────
def _check_frequency_and_duplicates(claim: ClaimInput) -> List[RiskFinding]:
    """Check for duplicate procedure codes and frequency concerns."""
    findings = []
    cpt_counts = {}

    for cpt in claim.procedure_codes:
        cpt_counts[cpt] = cpt_counts.get(cpt, 0) + 1

    for cpt, count in cpt_counts.items():
        if count > 1:
            # Some codes are legitimately billed in multiples (e.g., PT units)
            if cpt in CPT_CODES and CPT_CODES[cpt]["category"] == "Physical Therapy":
                if count > 4:
                    findings.append(RiskFinding(
                        rule_name="Excessive Therapy Units",
                        severity="MEDIUM",
                        category="Compliance",
                        description=f"Procedure '{cpt}' is billed {count} times. More than 4 units of therapy per session may require justification.",
                        recommendation="Document medical necessity for each unit. Consider if all units were truly provided during the encounter.",
                        score_impact=8,
                    ))
            else:
                findings.append(RiskFinding(
                    rule_name="Duplicate Procedure Code",
                    severity="HIGH",
                    category="Coding",
                    description=f"Procedure code '{cpt}' appears {count} times on the same claim. Unless performed on different anatomical sites with appropriate modifiers, this may be denied as a duplicate.",
                    recommendation="If performed on different sites, add laterality modifiers (LT/RT) or modifier 76/77 for repeat procedures. Otherwise, remove the duplicate.",
                    score_impact=15,
                ))

    return findings


# ─────────────────────────────────────────────────────────────
# RULE 6: PAYER-SPECIFIC RULES
# ─────────────────────────────────────────────────────────────
def _check_payer_rules(claim: ClaimInput) -> List[RiskFinding]:
    """Check payer-specific restrictions (LCD, age limits, etc.)."""
    findings = []
    payer_config = PAYER_RULES.get(claim.payer_type, PAYER_RULES["Commercial"])

    # LCD / Coverage restrictions
    for lcd in payer_config.get("lcd_restrictions", []):
        if lcd["cpt"] in claim.procedure_codes:
            findings.append(RiskFinding(
                rule_name="Payer Coverage Restriction",
                severity="MEDIUM",
                category="Payer",
                description=f"{claim.payer_type} coverage note for CPT {lcd['cpt']}: {lcd['note']}.",
                recommendation="Ensure documentation meets the payer's coverage criteria. Include records of conservative treatment attempts if applicable.",
                score_impact=10,
            ))

    # Age restrictions
    if claim.patient_age is not None:
        for cpt, age_rule in payer_config.get("age_restrictions", {}).items():
            if cpt in claim.procedure_codes:
                if claim.patient_age < age_rule.get("min_age", 0):
                    findings.append(RiskFinding(
                        rule_name="Age-Based Coverage Restriction",
                        severity="HIGH",
                        category="Payer",
                        description=f"Patient age ({claim.patient_age}) does not meet {claim.payer_type} minimum age requirement of {age_rule['min_age']} for CPT {cpt}. {age_rule['note']}.",
                        recommendation="Verify patient eligibility. If the procedure is medically necessary regardless of age, submit with supporting documentation and an appeal letter.",
                        score_impact=18,
                    ))

    return findings


# ─────────────────────────────────────────────────────────────
# RULE 7: MISSING INFORMATION
# ─────────────────────────────────────────────────────────────
def _check_missing_information(claim: ClaimInput) -> List[RiskFinding]:
    """Check for required fields that are missing."""
    findings = []

    if not claim.diagnosis_codes or all(dx == "" for dx in claim.diagnosis_codes):
        findings.append(RiskFinding(
            rule_name="Missing Diagnosis Code",
            severity="HIGH",
            category="Completeness",
            description="No diagnosis code (ICD-10) was provided. Every claim requires at least one valid diagnosis code.",
            recommendation="Add the primary diagnosis code that supports the medical necessity of the services rendered.",
            score_impact=20,
        ))

    if not claim.procedure_codes or all(cpt == "" for cpt in claim.procedure_codes):
        findings.append(RiskFinding(
            rule_name="Missing Procedure Code",
            severity="HIGH",
            category="Completeness",
            description="No procedure code (CPT) was provided. Every claim requires at least one valid procedure code.",
            recommendation="Add the CPT code(s) for the service(s) performed during the encounter.",
            score_impact=20,
        ))

    if not claim.provider_npi:
        findings.append(RiskFinding(
            rule_name="Missing Provider NPI",
            severity="MEDIUM",
            category="Completeness",
            description="No rendering provider NPI was included. Most payers require a valid 10-digit NPI.",
            recommendation="Add the rendering provider's NPI number. Verify it is active on NPPES.",
            score_impact=8,
        ))

    if not claim.date_of_service:
        findings.append(RiskFinding(
            rule_name="Missing Date of Service",
            severity="MEDIUM",
            category="Completeness",
            description="No date of service was provided.",
            recommendation="Add the date the service was rendered (YYYY-MM-DD format).",
            score_impact=8,
        ))

    return findings


# ─────────────────────────────────────────────────────────────
# RULE 8: PRIOR AUTHORIZATION
# ─────────────────────────────────────────────────────────────
def _check_authorization(claim: ClaimInput) -> List[RiskFinding]:
    """Check if any procedures require prior authorization."""
    findings = []
    payer_config = PAYER_RULES.get(claim.payer_type, PAYER_RULES["Commercial"])
    auth_required = set(payer_config.get("auth_required_cpt", []))

    for cpt in claim.procedure_codes:
        if cpt in auth_required:
            cpt_desc = CPT_CODES.get(cpt, {}).get("description", cpt)
            findings.append(RiskFinding(
                rule_name="Prior Authorization Required",
                severity="HIGH",
                category="Authorization",
                description=f"Procedure '{cpt}' ({cpt_desc}) requires prior authorization from {claim.payer_type}. Submitting without authorization is a common reason for denial.",
                recommendation=f"Obtain prior authorization from {claim.payer_type} before submitting this claim. Include clinical documentation supporting medical necessity.",
                score_impact=15,
            ))

        # Also check the CPT database for inherent auth requirements
        if cpt in CPT_CODES and CPT_CODES[cpt].get("requires_auth", False) and cpt not in auth_required:
            cpt_desc = CPT_CODES[cpt]["description"]
            findings.append(RiskFinding(
                rule_name="Authorization Commonly Required",
                severity="MEDIUM",
                category="Authorization",
                description=f"Procedure '{cpt}' ({cpt_desc}) commonly requires prior authorization across most payers. Verify with {claim.payer_type}.",
                recommendation="Contact the payer to confirm whether prior authorization is needed before procedure.",
                score_impact=8,
            ))

    return findings
