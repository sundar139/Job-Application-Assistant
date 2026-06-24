from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.networking import (
    Contact,
    ContactCreate,
    ContactUpdate,
    LinkedinQuery,
    NetworkingGenerationRequest,
    NetworkingStrategy,
)
from app.services.networking.contact_tracker_service import (
    create_contact,
    delete_contact,
    list_contacts,
    update_contact,
)
from app.services.networking.linkedin_query_generator import generate_linkedin_queries
from app.services.networking.networking_strategy_generator import (
    generate_networking_strategy,
)
from app.services.resume_generation_service import (
    get_latest_structured_sources_for_chat,
)
from app.services.strategy.strategy_package_service import (
    get_latest_networking_strategy,
    persist_networking_strategy,
)

router = APIRouter(prefix="/api", tags=["networking"])


class LinkedinQueryInput(BaseModel):
    company_name: str = Field(min_length=1)
    job_title: str = Field(min_length=1)
    role_keywords: list[str] = Field(default_factory=list)
    has_ksu_education: bool = False

    model_config = ConfigDict(extra="forbid")


def _has_ksu(profile) -> bool:
    for entry in profile.education:
        if "kennesaw state" in (entry.institution or "").lower():
            return True
    return False


@router.post("/networking/linkedin-queries", response_model=list[LinkedinQuery])
def linkedin_queries_direct(
    payload: LinkedinQueryInput,
    _: Session = Depends(get_db),
) -> list[LinkedinQuery]:
    return generate_linkedin_queries(
        company_name=payload.company_name,
        job_title=payload.job_title,
        role_keywords=payload.role_keywords,
        has_ksu_education=payload.has_ksu_education,
    )


@router.post("/chats/{chat_id}/networking/generate", response_model=NetworkingStrategy)
def generate_networking_for_chat(
    chat_id: str,
    db: Session = Depends(get_db),
) -> NetworkingStrategy:
    jd, profile, _projects, _experience = get_latest_structured_sources_for_chat(db, chat_id)
    company = (jd.company_name or "").strip()
    title = (jd.job_title or "").strip()
    if not company or not title:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job description must include company name and job title",
        )

    role_keywords = [item for item in jd.required_skills[:3] if item.strip()] or [title]
    strategy = generate_networking_strategy(
        NetworkingGenerationRequest(
            chat_id=chat_id,
            company_name=company,
            job_title=title,
            role_keywords=role_keywords,
            has_ksu_education=_has_ksu(profile),
        )
    )
    persist_networking_strategy(db, chat_id, strategy)
    return strategy


@router.get("/chats/{chat_id}/networking/latest", response_model=NetworkingStrategy)
def latest_networking_for_chat(
    chat_id: str,
    db: Session = Depends(get_db),
) -> NetworkingStrategy:
    strategy = get_latest_networking_strategy(db, chat_id)
    if strategy is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Networking strategy not found",
        )
    return strategy


@router.get("/chats/{chat_id}/contacts", response_model=list[Contact])
def list_contacts_for_chat(
    chat_id: str,
    db: Session = Depends(get_db),
) -> list[Contact]:
    return list_contacts(db, chat_id)


@router.post(
    "/chats/{chat_id}/contacts",
    response_model=Contact,
    status_code=status.HTTP_201_CREATED,
)
def create_contact_for_chat(
    chat_id: str,
    payload: ContactCreate,
    db: Session = Depends(get_db),
) -> Contact:
    try:
        return create_contact(db, chat_id, payload)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.patch("/contacts/{contact_id}", response_model=Contact)
def update_contact_endpoint(
    contact_id: str,
    payload: ContactUpdate,
    db: Session = Depends(get_db),
) -> Contact:
    updated = update_contact(db, contact_id, payload)
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found",
        )
    return updated


@router.delete("/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact_endpoint(
    contact_id: str,
    db: Session = Depends(get_db),
) -> None:
    if not delete_contact(db, contact_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contact not found",
        )
