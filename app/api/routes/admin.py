# app/api/routes/admin.py
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session
from app.domain.models import Film, ProcessingJob
from app.domain.repository import FilmRepository, ProcessingJobRepository
from app.domain.schemas import FilmCreate, FilmRead, ProcessingJobRead
from app.services.processing_job import run_processing_job

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/films", response_model=FilmRead, status_code=201)
async def create_film(
    data: FilmCreate,
    session: AsyncSession = Depends(get_db_session),
):
    repo = FilmRepository(session)
    film = Film(**data.model_dump())
    return await repo.create(film)


@router.delete("/films/{film_id}", status_code=204)
async def delete_film(
    film_id: int,
    session: AsyncSession = Depends(get_db_session),
):
    repo = FilmRepository(session)
    film = await repo.get(film_id)
    if not film:
        raise HTTPException(status_code=404, detail="Film not found")
    await repo.delete(film_id)


@router.post("/films/{film_id}/subtitles/url", status_code=200)
async def set_subtitles_url(
    film_id: int,
    url: str,
    session: AsyncSession = Depends(get_db_session),
):
    repo = FilmRepository(session)
    film = await repo.get(film_id)
    if not film:
        raise HTTPException(status_code=404, detail="Film not found")
    await repo.update(film_id, subtitle_source=url)
    return {"subtitle_source": url}


@router.post("/films/{film_id}/subtitles/file", status_code=200)
async def upload_subtitles_file(
    film_id: int,
    file: UploadFile,
    session: AsyncSession = Depends(get_db_session),
):
    repo = FilmRepository(session)
    film = await repo.get(film_id)
    if not film:
        raise HTTPException(status_code=404, detail="Film not found")

    path = f"/uploads/{film_id}_{file.filename}"
    content = await file.read()
    with open(path, "wb") as f:
        f.write(content)

    await repo.update(film_id, subtitle_source=path)
    return {"subtitle_source": path}


@router.post("/films/{film_id}/subtitles/text", status_code=200)
async def set_subtitles_text(
    film_id: int,
    text: str,
    session: AsyncSession = Depends(get_db_session),
):
    repo = FilmRepository(session)
    film = await repo.get(film_id)
    if not film:
        raise HTTPException(status_code=404, detail="Film not found")

    path = f"/uploads/{film_id}_subtitles.vtt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

    await repo.update(film_id, subtitle_source=path)
    return {"subtitle_source": path}


@router.post(
    "/films/{film_id}/process", response_model=ProcessingJobRead, status_code=202
)
async def process_film(
    film_id: int,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db_session),
):
    film_repo = FilmRepository(session)
    film = await film_repo.get(film_id)
    if not film:
        raise HTTPException(status_code=404, detail="Film not found")
    if not film.subtitle_source:
        raise HTTPException(status_code=400, detail="Film has no subtitle source")

    job_repo = ProcessingJobRepository(session)
    job = await job_repo.create(ProcessingJob(film_id=film_id))

    background_tasks.add_task(
        run_processing_job,
        film_id=film_id,
        vtt_path=film.subtitle_source,
        job_id=job.id,
    )

    return job


@router.get("/films/{film_id}/jobs/latest", response_model=ProcessingJobRead)
async def get_latest_job(
    film_id: int,
    session: AsyncSession = Depends(get_db_session),
):
    repo = ProcessingJobRepository(session)
    job = await repo.get_latest_by_film(film_id)
    if not job:
        raise HTTPException(status_code=404, detail="No jobs found for this film")
    return job
