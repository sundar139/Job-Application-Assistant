from app.models.fit import FitReport, GapAnalysis, RecommendationDecision


def build_recommendation_decision(
    report: FitReport,
    gap_analysis: GapAnalysis,
) -> RecommendationDecision:
    risk_notes = list(report.warnings)
    if gap_analysis.critical_gaps:
        risk_notes.append(
            f"{len(gap_analysis.critical_gaps)} critical gaps identified for this role."
        )
    if report.overall_score < 60.0:
        risk_notes.append("Low-fit threshold blocks generation until critical gaps are resolved.")

    return RecommendationDecision(
        score_band=report.score_band,
        recommendation=report.recommendation,
        resume_generation_allowed=report.resume_generation_allowed,
        cover_letter_generation_allowed=report.cover_letter_generation_allowed,
        risk_notes=risk_notes,
    )