import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models
from app.models.claim_risk import ClaimRisk, ClaimRiskReport


def build_claim_risk_report(
    risks: list[ClaimRisk],
    *,
    chat_id: str | None = None,
    artifact_type: str | None = None,
) -> ClaimRiskReport:
    high = sum(1 for risk in risks if risk.risk_level == "high")
    medium = sum(1 for risk in risks if risk.risk_level == "medium")
    low = sum(1 for risk in risks if risk.risk_level == "low")

    warnings: list[str] = []
    for risk in risks:
        if risk.risk_level in ("medium", "high"):
            # No warning is hidden: every elevated-risk claim surfaces a warning.
            warnings.append(f"[{risk.risk_level}] {risk.claim_text}: {risk.reason}")

    return ClaimRiskReport(
        chat_id=chat_id,
        artifact_type=artifact_type,
        total_claims=len(risks),
        high_risk_count=high,
        medium_risk_count=medium,
        low_risk_count=low,
        claim_risks=risks,
        warnings=warnings,
    )


def persist_claim_risks(
    db: Session,
    chat_id: str | None,
    risks: list[ClaimRisk],
) -> None:
    for risk in risks:
        db.add(
            models.ClaimRiskRecord(
                chat_id=chat_id,
                artifact_type=risk.artifact_type,
                risk_level=risk.risk_level,
                payload_json=json.dumps(risk.model_dump(mode="json"), ensure_ascii=False),
            )
        )
    db.commit()


def list_claim_risks(
    db: Session,
    *,
    chat_id: str | None = None,
    risk_level: str | None = None,
) -> list[ClaimRisk]:
    stmt = select(models.ClaimRiskRecord).order_by(models.ClaimRiskRecord.created_at)
    if chat_id is not None:
        stmt = stmt.where(models.ClaimRiskRecord.chat_id == chat_id)
    if risk_level is not None:
        stmt = stmt.where(models.ClaimRiskRecord.risk_level == risk_level)
    return [
        ClaimRisk.model_validate(json.loads(row.payload_json))
        for row in db.scalars(stmt).all()
    ]
