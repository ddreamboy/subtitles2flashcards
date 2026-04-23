import enum
from datetime import datetime

from sqlalchemy import JSON, ForeignKey, func
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, declarative_base, mapped_column

Base = declarative_base()


class Film(Base):
    __tablename__ = "films"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    poster_url: Mapped[str | None]
    description: Mapped[str | None]
    subtitle_language: Mapped[str]
    target_languages: Mapped[list[str]] = mapped_column(JSON, default=list)
    subtitle_source: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=func.now())
    deleted_at: Mapped[datetime | None]


class FilmWord(Base):
    __tablename__ = "film_words"

    id: Mapped[int] = mapped_column(primary_key=True)
    film_id: Mapped[int] = mapped_column(ForeignKey("films.id"))
    word: Mapped[str]
    translation: Mapped[str | None]
    frequency: Mapped[int] = mapped_column(default=1)
    timestamp_start: Mapped[str]
    timestamp_end: Mapped[str]
    context_text: Mapped[str | None]
    deleted_at: Mapped[datetime | None]


class ProcessingJobStatus(enum.StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


class ProcessingJob(Base):
    __tablename__ = "processing_jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    film_id: Mapped[int] = mapped_column(ForeignKey("films.id"))
    status: Mapped[ProcessingJobStatus] = mapped_column(
        SAEnum(ProcessingJobStatus), default=ProcessingJobStatus.PENDING
    )
    progress: Mapped[int] = mapped_column(default=0)
    error: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(default=func.now())
    finished_at: Mapped[datetime | None]
    deleted_at: Mapped[datetime | None]
