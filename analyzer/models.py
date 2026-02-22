"""
Data models for the Medical Code Risk Analyzer.
Uses dataclasses for clean, type-safe data structures.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class ClaimInput:
    """Represents a medical claim to be analyzed."""
    diagnosis_codes: List[str]           # ICD-10 codes (e.g., ["E11.9", "I10"])
    procedure_codes: List[str]           # CPT codes (e.g., ["99213", "93000"])
    modifiers: List[str] = field(default_factory=list)        # Modifier codes (e.g., ["25", "59"])
    payer_type: str = "Commercial"       # Medicare, Medicaid, Commercial
    provider_npi: str = ""               # 10-digit NPI (optional for demo)
    patient_age: Optional[int] = None    # Patient age (no PHI — just demographic)
    date_of_service: str = ""            # Date string (YYYY-MM-DD)
    place_of_service: str = "11"         # POS code (11 = Office)
    claim_amount: float = 0.0            # Total billed amount
    claim_id: str = ""                   # Optional identifier for batch mode


@dataclass
class RiskFinding:
    """A single risk finding/flag from the analysis."""
    rule_name: str                       # e.g., "Bundling Conflict"
    severity: str                        # "HIGH", "MEDIUM", "LOW"
    category: str                        # e.g., "Coding", "Payer", "Compliance"
    description: str                     # Human-readable explanation
    recommendation: str                  # Suggested action
    score_impact: int                    # Points added to risk score (0-100)


@dataclass
class RiskAssessment:
    """Complete risk assessment result for a claim."""
    overall_score: int                   # 0–100
    risk_level: str                      # "LOW", "MEDIUM", "HIGH"
    findings: List[RiskFinding] = field(default_factory=list)
    total_findings: int = 0
    high_findings: int = 0
    medium_findings: int = 0
    low_findings: int = 0
    analyzed_at: str = ""
    claim_id: str = ""

    def __post_init__(self):
        if not self.analyzed_at:
            self.analyzed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.total_findings = len(self.findings)
        self.high_findings = sum(1 for f in self.findings if f.severity == "HIGH")
        self.medium_findings = sum(1 for f in self.findings if f.severity == "MEDIUM")
        self.low_findings = sum(1 for f in self.findings if f.severity == "LOW")
