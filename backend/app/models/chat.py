from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ChatCreate(BaseModel):
    company_name: str | None = None
    job_title: str | None = None
    notes: str | None = None


class ChatUpdate(BaseModel):
    company_name: str | None = None
    job_title: str | None = None
    notes: str | None = None
    status: str | None = None


class ChatRead(BaseModel):
    id: str
    company_name: str | None = None
    job_title: str | None = None
    status: str
    notes: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
