from typing import Dict
from ..models.investigation import Investigation

class ScoringEngine:
    @staticmethod
    def compute(investigation: Investigation) -> tuple[int, str]:
        """Weighted credibility score (0-100)."""
        score = 50
        factors = []

        # Domain age
        if investigation.domain_intel and investigation.domain_intel.whois_age_days:
            age_score = min(30, investigation.domain_intel.whois_age_days // 365 * 5)
            score += age_score
            factors.append(f"Domain age: +{age_score}")

        # Early source
        if investigation.timeline and investigation.earliest_source:
            score += 20
            factors.append("Earliest source identified: +20")

        # Low emotional language
        if not any(e.get("emotional_language", False) for e in [investigation.__dict__]):  # simplified
            score += 15
            factors.append("Low sensationalism: +15")

        # Media forensics
        if investigation.media_findings and investigation.media_findings.exif_present:
            score += 10
            factors.append("Original metadata present: +10")

        # Propagation
        score += min(15, investigation.propagation.total_mentions * 2)

        score = max(0, min(100, score))
        justification = " | ".join(factors) or "Neutral factors"
        confidence = "HIGH" if len(investigation.timeline) > 5 else "MEDIUM" if len(investigation.timeline) > 2 else "LOW"

        return score, justification, confidence