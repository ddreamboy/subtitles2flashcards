import traceback

from app.core.db import async_session_factory
from app.domain.models import ProcessingJobStatus
from app.domain.repository import FilmWordRepository, ProcessingJobRepository
from app.services.subtitle_processor import process_subtitles


async def run_processing_job(film_id: int, vtt_path: str, job_id: int) -> None:
    film_words = []

    async with async_session_factory() as session:
        job_repo = ProcessingJobRepository(session)
        await job_repo.update_status(job_id, ProcessingJobStatus.PROCESSING)

    try:
        async for film_word, current, total in process_subtitles(film_id, vtt_path):
            if film_word:
                film_words.append(film_word)

            if not film_word and total > 0 and (current % 10 == 0 or current == total):
                progress = int(current / total * 100)
                async with async_session_factory() as session:
                    job_repo = ProcessingJobRepository(session)
                    await job_repo.update_progress(job_id, progress)

        async with async_session_factory() as session:
            word_repo = FilmWordRepository(session)
            await word_repo.bulk_create(film_words)

            job_repo = ProcessingJobRepository(session)
            await job_repo.update_status(job_id, ProcessingJobStatus.DONE)

    except Exception:
        error_msg = traceback.format_exc()
        async with async_session_factory() as session:
            job_repo = ProcessingJobRepository(session)
            await job_repo.update_status(
                job_id, ProcessingJobStatus.FAILED, error=str(error_msg)
            )
