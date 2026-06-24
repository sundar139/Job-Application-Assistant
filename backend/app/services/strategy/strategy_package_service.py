import json
from datetime import UTC, datetime

from sqlalchemy import asc, desc, select
from sqlalchemy.orm import Session

from app.db import models
from app.models.email import EmailContent
from app.models.fit import score_band_for
from app.models.networking import (
    NetworkingGenerationRequest,
    NetworkingStrategy,
)
from app.models.strategy import (
    StrategyGenerationRequest,
    StrategyGenerationResponse,
    StrategyPackage,
)
from app.services.chat_service import get_chat
from app.services.metrics import metrics_logger, pipeline_metrics
from app.services.networking.networking_strategy_generator import (
    generate_networking_strategy,
)
from app.services.strategy.application_strategy_generator import (
    generate_application_strategy,
)
from app.services.strategy.email_generator import generate_emails
from app.services.strategy.interview_prep_generator import generate_interview_prep


def _selected_projects(request: StrategyGenerationRequest) -> list[str]:
    if request.resume_content is not None and request.resume_content.projects:
        return [item.name for item in request.resume_content.projects]
    if request.fit_report.top_project_candidates:
        return [item.project_name for item in request.fit_report.top_project_candidates]
    return [item.name for item in request.profile.projects[:4]]


def _has_ksu_education(request: StrategyGenerationRequest) -> bool:
    for entry in request.profile.education:
        if "kennesaw state" in (entry.institution or "").lower():
            return True
    return False


def _role_keywords(request: StrategyGenerationRequest) -> list[str]:
    keywords = [item for item in request.job_description.required_skills[:3] if item.strip()]
    if keywords:
        return keywords
    title = (request.job_description.job_title or "").strip()
    return [title] if title else []


def build_strategy_package(
    request: StrategyGenerationRequest,
) -> StrategyGenerationResponse:
    jd = request.job_description
    company = (jd.company_name or "").strip()
    title = (jd.job_title or "").strip()
    if not company or not title:
        return StrategyGenerationResponse(
            blocked=True,
            reason="Job description must include company name and job title.",
        )

    fit = request.fit_report
    application_strategy = generate_application_strategy(request)
    interview_prep = generate_interview_prep(request)

    email_response = generate_emails(request)
    emails = email_response.emails

    networking_strategy = generate_networking_strategy(
        NetworkingGenerationRequest(
            chat_id=request.chat_id,
            company_name=company,
            job_title=title,
            role_keywords=_role_keywords(request),
            has_ksu_education=_has_ksu_education(request),
        )
    )

    warnings = list(application_strategy.warnings)
    warnings.extend(email_response.warnings)

    package = StrategyPackage(
        chat_id=request.chat_id,
        company_name=company,
        job_title=title,
        overall_score=fit.overall_score,
        score_band=score_band_for(fit.overall_score),
        selected_project_names=_selected_projects(request),
        application_strategy=application_strategy,
        interview_prep=interview_prep,
        emails=emails,
        networking_strategy=networking_strategy,
        warnings=warnings,
        fit_report_id=fit.id,
        cover_letter_content_id=request.cover_letter_content_id,
        generated_at=datetime.now(UTC),
    )

    return StrategyGenerationResponse(
        blocked=False,
        reason=None,
        strategy_package=package,
        warnings=warnings,
    )


def generate_and_persist_strategy_package(
    db: Session,
    request: StrategyGenerationRequest,
) -> StrategyGenerationResponse:
    if request.chat_id and get_chat(db, request.chat_id) is None:
        raise ValueError("Chat not found")

    response = build_strategy_package(request)
    if response.blocked or response.strategy_package is None or not request.chat_id:
        return response

    package = response.strategy_package
    record = models.StrategyPackageRecord(
        chat_id=request.chat_id,
        fit_report_id=package.fit_report_id,
        resume_content_id=package.resume_content_id,
        cover_letter_content_id=package.cover_letter_content_id,
        payload_json=json.dumps(package.model_dump(mode="json"), ensure_ascii=False),
        validation_status="valid",
    )
    db.add(record)

    for email in package.emails:
        db.add(
            models.GeneratedEmailRecord(
                chat_id=request.chat_id,
                email_type=email.email_type,
                payload_json=json.dumps(email.model_dump(mode="json"), ensure_ascii=False),
                validation_status="valid"
                if email.validation_result.is_valid
                else "invalid",
            )
        )

    db.add(
        models.NetworkingPlanRecord(
            chat_id=request.chat_id,
            payload_json=json.dumps(
                package.networking_strategy.model_dump(mode="json"), ensure_ascii=False
            ),
        )
    )

    db.commit()

    pipeline_metrics.record_strategy_generation(
        db, chat_id=request.chat_id, strategy_package=package
    )
    metrics_logger.log_application_package_summary(
        db,
        chat_id=request.chat_id,
        warning_count=len(package.warnings),
        status="success",
    )
    return response


def get_latest_strategy_package(db: Session, chat_id: str) -> StrategyPackage | None:
    stmt = (
        select(models.StrategyPackageRecord)
        .where(models.StrategyPackageRecord.chat_id == chat_id)
        .order_by(desc(models.StrategyPackageRecord.created_at))
    )
    row = db.scalars(stmt).first()
    if row is None:
        return None
    return StrategyPackage.model_validate(json.loads(row.payload_json))


def persist_generated_emails(
    db: Session,
    chat_id: str,
    emails: list[EmailContent],
) -> None:
    for email in emails:
        db.add(
            models.GeneratedEmailRecord(
                chat_id=chat_id,
                email_type=email.email_type,
                payload_json=json.dumps(email.model_dump(mode="json"), ensure_ascii=False),
                validation_status="valid"
                if email.validation_result.is_valid
                else "invalid",
            )
        )
    db.commit()


def list_generated_emails(db: Session, chat_id: str) -> list[EmailContent]:
    stmt = (
        select(models.GeneratedEmailRecord)
        .where(models.GeneratedEmailRecord.chat_id == chat_id)
        .order_by(asc(models.GeneratedEmailRecord.created_at))
    )
    return [
        EmailContent.model_validate(json.loads(row.payload_json))
        for row in db.scalars(stmt).all()
    ]


def persist_networking_strategy(
    db: Session,
    chat_id: str,
    strategy: NetworkingStrategy,
) -> None:
    db.add(
        models.NetworkingPlanRecord(
            chat_id=chat_id,
            payload_json=json.dumps(strategy.model_dump(mode="json"), ensure_ascii=False),
        )
    )
    db.commit()


def get_latest_networking_strategy(db: Session, chat_id: str) -> NetworkingStrategy | None:
    stmt = (
        select(models.NetworkingPlanRecord)
        .where(models.NetworkingPlanRecord.chat_id == chat_id)
        .order_by(desc(models.NetworkingPlanRecord.created_at))
    )
    row = db.scalars(stmt).first()
    if row is None:
        return None
    return NetworkingStrategy.model_validate(json.loads(row.payload_json))
