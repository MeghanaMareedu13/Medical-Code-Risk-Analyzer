"""
Synthetic Medical Code Database
Contains ICD-10, CPT, modifier, and payer rule reference data.
No PHI — all data is publicly available code definitions.
"""

# ─────────────────────────────────────────────────────────────
# ICD-10 DIAGNOSIS CODES
# ─────────────────────────────────────────────────────────────
ICD10_CODES = {
    # Endocrine
    "E11.9":  {"description": "Type 2 diabetes mellitus without complications", "category": "Endocrine", "risk_weight": 1.0, "chronic": True},
    "E11.65": {"description": "Type 2 diabetes mellitus with hyperglycemia", "category": "Endocrine", "risk_weight": 1.2, "chronic": True},
    "E78.5":  {"description": "Dyslipidemia, unspecified", "category": "Endocrine", "risk_weight": 0.8, "chronic": True},
    "E03.9":  {"description": "Hypothyroidism, unspecified", "category": "Endocrine", "risk_weight": 0.7, "chronic": True},

    # Circulatory
    "I10":    {"description": "Essential (primary) hypertension", "category": "Circulatory", "risk_weight": 0.9, "chronic": True},
    "I25.10": {"description": "Atherosclerotic heart disease of native coronary artery", "category": "Circulatory", "risk_weight": 1.5, "chronic": True},
    "I48.91": {"description": "Unspecified atrial fibrillation", "category": "Circulatory", "risk_weight": 1.3, "chronic": True},
    "I50.9":  {"description": "Heart failure, unspecified", "category": "Circulatory", "risk_weight": 1.8, "chronic": True},

    # Respiratory
    "J06.9":  {"description": "Acute upper respiratory infection, unspecified", "category": "Respiratory", "risk_weight": 0.5, "chronic": False},
    "J18.9":  {"description": "Pneumonia, unspecified organism", "category": "Respiratory", "risk_weight": 1.4, "chronic": False},
    "J44.1":  {"description": "COPD with acute exacerbation", "category": "Respiratory", "risk_weight": 1.6, "chronic": True},
    "J45.20": {"description": "Mild intermittent asthma, uncomplicated", "category": "Respiratory", "risk_weight": 0.8, "chronic": True},

    # Musculoskeletal
    "M54.5":  {"description": "Low back pain", "category": "Musculoskeletal", "risk_weight": 0.6, "chronic": False},
    "M79.3":  {"description": "Panniculitis, unspecified", "category": "Musculoskeletal", "risk_weight": 0.5, "chronic": False},
    "M17.11": {"description": "Primary osteoarthritis, right knee", "category": "Musculoskeletal", "risk_weight": 1.0, "chronic": True},
    "M54.2":  {"description": "Cervicalgia", "category": "Musculoskeletal", "risk_weight": 0.6, "chronic": False},

    # Mental Health
    "F32.1":  {"description": "Major depressive disorder, single episode, moderate", "category": "Mental Health", "risk_weight": 1.0, "chronic": False},
    "F41.1":  {"description": "Generalized anxiety disorder", "category": "Mental Health", "risk_weight": 0.9, "chronic": True},

    # Genitourinary
    "N39.0":  {"description": "Urinary tract infection, site not specified", "category": "Genitourinary", "risk_weight": 0.6, "chronic": False},
    "N18.3":  {"description": "Chronic kidney disease, stage 3", "category": "Genitourinary", "risk_weight": 1.5, "chronic": True},

    # Neoplasms
    "C34.90": {"description": "Malignant neoplasm of unspecified part of bronchus or lung", "category": "Neoplasm", "risk_weight": 2.0, "chronic": False},
    "C50.911":{"description": "Malignant neoplasm of unspecified site of right female breast", "category": "Neoplasm", "risk_weight": 1.8, "chronic": False},

    # Injuries / Symptoms
    "R10.9":  {"description": "Unspecified abdominal pain", "category": "Symptoms", "risk_weight": 0.4, "chronic": False},
    "R05.9":  {"description": "Cough, unspecified", "category": "Symptoms", "risk_weight": 0.3, "chronic": False},
    "S62.001A":{"description": "Unspecified fracture of navicular bone of right wrist, initial", "category": "Injury", "risk_weight": 0.7, "chronic": False},
    "Z23":    {"description": "Encounter for immunization", "category": "Preventive", "risk_weight": 0.2, "chronic": False},

    # Digestive
    "K21.0":  {"description": "GERD with esophagitis", "category": "Digestive", "risk_weight": 0.7, "chronic": True},
    "K57.30": {"description": "Diverticulosis of large intestine without perforation", "category": "Digestive", "risk_weight": 0.8, "chronic": True},
}


# ─────────────────────────────────────────────────────────────
# CPT PROCEDURE CODES
# ─────────────────────────────────────────────────────────────
CPT_CODES = {
    # E/M Office Visits
    "99211": {"description": "Office visit, established patient — minimal", "category": "E/M", "typical_allowed": 25.0, "risk_weight": 0.3, "requires_auth": False},
    "99212": {"description": "Office visit, established patient — straightforward", "category": "E/M", "typical_allowed": 55.0, "risk_weight": 0.4, "requires_auth": False},
    "99213": {"description": "Office visit, established patient — low complexity", "category": "E/M", "typical_allowed": 95.0, "risk_weight": 0.5, "requires_auth": False},
    "99214": {"description": "Office visit, established patient — moderate complexity", "category": "E/M", "typical_allowed": 140.0, "risk_weight": 0.7, "requires_auth": False},
    "99215": {"description": "Office visit, established patient — high complexity", "category": "E/M", "typical_allowed": 200.0, "risk_weight": 1.0, "requires_auth": False},
    "99203": {"description": "Office visit, new patient — low complexity", "category": "E/M", "typical_allowed": 110.0, "risk_weight": 0.6, "requires_auth": False},
    "99204": {"description": "Office visit, new patient — moderate complexity", "category": "E/M", "typical_allowed": 170.0, "risk_weight": 0.8, "requires_auth": False},
    "99205": {"description": "Office visit, new patient — high complexity", "category": "E/M", "typical_allowed": 240.0, "risk_weight": 1.1, "requires_auth": False},

    # Diagnostics
    "93000": {"description": "Electrocardiogram (ECG/EKG), 12-lead", "category": "Diagnostic", "typical_allowed": 35.0, "risk_weight": 0.5, "requires_auth": False},
    "71046": {"description": "Chest X-ray, 2 views", "category": "Diagnostic", "typical_allowed": 45.0, "risk_weight": 0.5, "requires_auth": False},
    "80053": {"description": "Comprehensive metabolic panel", "category": "Lab", "typical_allowed": 25.0, "risk_weight": 0.3, "requires_auth": False},
    "85025": {"description": "Complete blood count (CBC) with differential", "category": "Lab", "typical_allowed": 15.0, "risk_weight": 0.3, "requires_auth": False},
    "81001": {"description": "Urinalysis, automated with microscopy", "category": "Lab", "typical_allowed": 10.0, "risk_weight": 0.2, "requires_auth": False},
    "83036": {"description": "Hemoglobin A1c", "category": "Lab", "typical_allowed": 20.0, "risk_weight": 0.3, "requires_auth": False},

    # Imaging
    "72148": {"description": "MRI lumbar spine without contrast", "category": "Imaging", "typical_allowed": 450.0, "risk_weight": 1.5, "requires_auth": True},
    "74177": {"description": "CT abdomen and pelvis with contrast", "category": "Imaging", "typical_allowed": 380.0, "risk_weight": 1.4, "requires_auth": True},
    "76856": {"description": "Pelvic ultrasound, complete", "category": "Imaging", "typical_allowed": 180.0, "risk_weight": 0.8, "requires_auth": False},
    "77067": {"description": "Screening mammography, bilateral", "category": "Imaging", "typical_allowed": 150.0, "risk_weight": 0.4, "requires_auth": False},

    # Procedures
    "10060": {"description": "Incision and drainage of abscess, simple", "category": "Surgery", "typical_allowed": 250.0, "risk_weight": 0.8, "requires_auth": False},
    "20610": {"description": "Arthrocentesis, major joint aspiration/injection", "category": "Surgery", "typical_allowed": 120.0, "risk_weight": 0.9, "requires_auth": False},
    "27447": {"description": "Total knee arthroplasty", "category": "Surgery", "typical_allowed": 1800.0, "risk_weight": 2.0, "requires_auth": True},
    "29881": {"description": "Arthroscopy, knee, surgical, with meniscectomy", "category": "Surgery", "typical_allowed": 900.0, "risk_weight": 1.6, "requires_auth": True},
    "43239": {"description": "Upper GI endoscopy with biopsy", "category": "Surgery", "typical_allowed": 350.0, "risk_weight": 1.2, "requires_auth": False},

    # Preventive
    "99395": {"description": "Preventive visit, established, 18-39 years", "category": "Preventive", "typical_allowed": 180.0, "risk_weight": 0.3, "requires_auth": False},
    "99396": {"description": "Preventive visit, established, 40-64 years", "category": "Preventive", "typical_allowed": 190.0, "risk_weight": 0.3, "requires_auth": False},
    "90471": {"description": "Immunization administration", "category": "Preventive", "typical_allowed": 25.0, "risk_weight": 0.2, "requires_auth": False},
    "96372": {"description": "Therapeutic injection, subcutaneous/intramuscular", "category": "Medicine", "typical_allowed": 30.0, "risk_weight": 0.5, "requires_auth": False},

    # Physical Therapy
    "97110": {"description": "Therapeutic exercises, each 15 min", "category": "Physical Therapy", "typical_allowed": 40.0, "risk_weight": 0.6, "requires_auth": False},
    "97140": {"description": "Manual therapy techniques, each 15 min", "category": "Physical Therapy", "typical_allowed": 40.0, "risk_weight": 0.6, "requires_auth": False},
}


# ─────────────────────────────────────────────────────────────
# MODIFIER CODES
# ─────────────────────────────────────────────────────────────
MODIFIERS = {
    "25": {"description": "Significant, separately identifiable E/M service", "requires_em": True, "risk_weight": 0.8},
    "26": {"description": "Professional component", "requires_em": False, "risk_weight": 0.3},
    "59": {"description": "Distinct procedural service", "requires_em": False, "risk_weight": 1.0},
    "76": {"description": "Repeat procedure by same physician", "requires_em": False, "risk_weight": 0.9},
    "77": {"description": "Repeat procedure by another physician", "requires_em": False, "risk_weight": 0.7},
    "XE": {"description": "Separate encounter", "requires_em": False, "risk_weight": 0.6},
    "XS": {"description": "Separate structure", "requires_em": False, "risk_weight": 0.6},
    "XP": {"description": "Separate practitioner", "requires_em": False, "risk_weight": 0.5},
    "XU": {"description": "Unusual non-overlapping service", "requires_em": False, "risk_weight": 0.7},
    "TC": {"description": "Technical component", "requires_em": False, "risk_weight": 0.3},
    "LT": {"description": "Left side", "requires_em": False, "risk_weight": 0.2},
    "RT": {"description": "Right side", "requires_em": False, "risk_weight": 0.2},
    "50": {"description": "Bilateral procedure", "requires_em": False, "risk_weight": 0.8},
    "51": {"description": "Multiple procedures", "requires_em": False, "risk_weight": 0.7},
    "52": {"description": "Reduced services", "requires_em": False, "risk_weight": 0.5},
}


# ─────────────────────────────────────────────────────────────
# BUNDLING CONFLICT PAIRS (CCI Edits)
# These code pairs should NOT be billed together without modifier
# ─────────────────────────────────────────────────────────────
BUNDLING_CONFLICTS = [
    # E/M level conflicts (same-level upcoding risk)
    {"code1": "99213", "code2": "99214", "reason": "Cannot bill two E/M levels on same date of service", "allow_modifier": False},
    {"code1": "99214", "code2": "99215", "reason": "Cannot bill two E/M levels on same date of service", "allow_modifier": False},
    {"code1": "99203", "code2": "99213", "reason": "Cannot bill new and established patient visits on same date", "allow_modifier": False},

    # Procedure bundling
    {"code1": "93000", "code2": "99213", "reason": "ECG often bundled with E/M — needs modifier 25 on E/M", "allow_modifier": True},
    {"code1": "93000", "code2": "99214", "reason": "ECG often bundled with E/M — needs modifier 25 on E/M", "allow_modifier": True},
    {"code1": "80053", "code2": "85025", "reason": "CMP and CBC may trigger audit if not medically justified", "allow_modifier": True},
    {"code1": "97110", "code2": "97140", "reason": "Therapeutic exercises and manual therapy need distinct documentation", "allow_modifier": True},

    # Imaging bundling
    {"code1": "72148", "code2": "99214", "reason": "MRI with E/M on same date requires clear documentation", "allow_modifier": True},

    # Lab panel bundling
    {"code1": "80053", "code2": "83036", "reason": "A1c is sometimes included in metabolic panels by some payers", "allow_modifier": True},
]


# ─────────────────────────────────────────────────────────────
# MEDICAL NECESSITY MAPPINGS
# Maps procedures to their commonly accepted diagnosis codes
# ─────────────────────────────────────────────────────────────
MEDICAL_NECESSITY = {
    "83036": {  # A1c
        "valid_dx": ["E11.9", "E11.65"],
        "reason": "Hemoglobin A1c requires diabetes or pre-diabetes diagnosis"
    },
    "93000": {  # ECG
        "valid_dx": ["I10", "I25.10", "I48.91", "I50.9", "R00.0"],
        "reason": "ECG requires cardiovascular-related diagnosis"
    },
    "72148": {  # MRI Lumbar
        "valid_dx": ["M54.5", "M54.2", "M51.16", "M47.816"],
        "reason": "Lumbar MRI requires spine/back-related diagnosis"
    },
    "77067": {  # Mammography
        "valid_dx": ["Z12.31", "C50.911", "N63.10"],
        "reason": "Screening mammography requires preventive or breast diagnosis"
    },
    "27447": {  # Total Knee
        "valid_dx": ["M17.11", "M17.12", "M17.0"],
        "reason": "Total knee replacement requires osteoarthritis diagnosis"
    },
    "43239": {  # Upper GI Endoscopy
        "valid_dx": ["K21.0", "K25.9", "R10.9", "K57.30"],
        "reason": "Upper GI endoscopy requires digestive tract diagnosis"
    },
}


# ─────────────────────────────────────────────────────────────
# PAYER-SPECIFIC RULES
# ─────────────────────────────────────────────────────────────
PAYER_RULES = {
    "Medicare": {
        "auth_required_cpt": ["27447", "29881", "72148", "74177"],
        "frequency_limits": {
            "77067": {"per_months": 12, "max_count": 1, "note": "Annual mammography screening"},
            "99396": {"per_months": 12, "max_count": 1, "note": "Annual preventive visit"},
            "83036": {"per_months": 3, "max_count": 1, "note": "A1c every 3 months maximum"},
        },
        "age_restrictions": {
            "77067": {"min_age": 40, "note": "Mammography screening covered age 40+"},
        },
        "lcd_restrictions": [
            {"cpt": "72148", "note": "LCD: Conservative therapy required for 6 weeks before MRI approval"},
            {"cpt": "27447", "note": "LCD: Must document failed conservative treatment (PT, injections)"},
        ],
        "denial_rate_modifier": 1.2,  # Medicare is stricter
    },
    "Medicaid": {
        "auth_required_cpt": ["27447", "29881", "72148", "74177", "43239"],
        "frequency_limits": {
            "99396": {"per_months": 12, "max_count": 1, "note": "Annual preventive visit"},
            "83036": {"per_months": 3, "max_count": 1, "note": "A1c every 3 months maximum"},
        },
        "age_restrictions": {},
        "lcd_restrictions": [],
        "denial_rate_modifier": 1.3,  # Medicaid has higher denial rates
    },
    "Commercial": {
        "auth_required_cpt": ["27447", "29881", "72148"],
        "frequency_limits": {
            "77067": {"per_months": 12, "max_count": 1, "note": "Annual mammography screening"},
            "83036": {"per_months": 6, "max_count": 1, "note": "A1c every 6 months"},
        },
        "age_restrictions": {},
        "lcd_restrictions": [],
        "denial_rate_modifier": 1.0,  # Baseline
    },
}


# ─────────────────────────────────────────────────────────────
# PLACE OF SERVICE CODES
# ─────────────────────────────────────────────────────────────
PLACE_OF_SERVICE = {
    "11": "Office",
    "21": "Inpatient Hospital",
    "22": "Outpatient Hospital",
    "23": "Emergency Room",
    "24": "Ambulatory Surgical Center",
    "31": "Skilled Nursing Facility",
    "81": "Independent Laboratory",
}
