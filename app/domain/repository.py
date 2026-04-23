from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.models import Film, FilmWord, ProcessingJob, ProcessingJobStatus


class FilmRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, film: Film) -> Film:
        self.session.add(film)
        await self.session.commit()
        await self.session.refresh(film)
        return film

    async def get(self, film_id: int) -> Film | None:
        return await self.session.get(Film, film_id)

    async def delete(self, film_id: int) -> None:
        film = await self.get(film_id)
        if film:
            film.deleted_at = datetime.now(timezone.utc)
            await self.session.commit()

    async def list(self) -> list[Film]:
        result = await self.session.execute(select(Film).where(Film.deleted_at.is_(None)))
        return list(result.scalars().all())

    async def update(self, film_id: int, **kwargs) -> Film | None:
        film = await self.session.get(Film, film_id)
        if not film:
            return None
        for k, v in kwargs.items():
            setattr(film, k, v)
        await self.session.commit()
        await self.session.refresh(film)
        return film


class FilmWordRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def bulk_create(self, film_words: list[FilmWord]) -> None:
        self.session.add_all(film_words)
        await self.session.commit()

    async def get_by_film_id(self, film_id: int) -> list[FilmWord]:
        result = await self.session.execute(
            select(FilmWord)
            .join(Film, Film.id == FilmWord.film_id)
            .where(FilmWord.film_id == film_id, Film.deleted_at.is_(None))
            .order_by(FilmWord.timestamp_start)
        )
        return list(result.scalars().all())


class ProcessingJobRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, job: ProcessingJob) -> ProcessingJob:
        self.session.add(job)
        await self.session.commit()
        await self.session.refresh(job)
        return job

    async def update_progress(self, job_id: int, progress: int) -> ProcessingJob | None:
        job = await self.session.get(ProcessingJob, job_id)
        if not job:
            return None

        job.progress = progress
        await self.session.commit()
        await self.session.refresh(job)
        return job

    async def update_status(
        self, job_id: int, status: ProcessingJobStatus, error: str | None = None
    ) -> ProcessingJob | None:
        job = await self.session.get(ProcessingJob, job_id)
        if not job:
            return None

        job.status = status
        job.error = error

        if status in (ProcessingJobStatus.DONE, ProcessingJobStatus.FAILED):
            job.finished_at = datetime.now(timezone.utc)

        await self.session.commit()
        await self.session.refresh(job)
        return job
