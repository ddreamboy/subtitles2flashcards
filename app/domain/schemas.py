from datetime import datetime

from pydantic import BaseModel

from app.domain.models import ProcessingJobStatus


class FilmCreate(BaseModel):
    title: str
    poster_url: str | None = None
    description: str | None = None
    subtitle_language: str = "en"
    target_languages: list[str] = ["ru"]
    subtitle_source: str | None = None


class FilmRead(BaseModel):
    id: int
    title: str
    poster_url: str | None
    description: str | None
    subtitle_language: str
    target_languages: list[str]
    subtitle_source: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class FilmWordRead(BaseModel):
    id: int
    word: str
    translation: str | None
    frequency: int
    timestamp_start: str
    timestamp_end: str
    context_text: str | None

    model_config = {"from_attributes": True}


class ProcessingJobRead(BaseModel):
    id: int
    film_id: int
    status: ProcessingJobStatus
    progress: int
    error: str | None
    created_at: datetime
    finished_at: datetime | None

    model_config = {"from_attributes": True}
