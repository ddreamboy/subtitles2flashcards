from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session
from app.domain.repository import FilmRepository, FilmWordRepository
from app.domain.schemas import FilmRead, FilmWordRead

router = APIRouter(prefix="/films", tags=["films"])


@router.get("/", response_model=list[FilmRead])
async def list_films(session: AsyncSession = Depends(get_db_session)):
    repo = FilmRepository(session)
    return await repo.list()


@router.get("/{film_id}", response_model=FilmRead)
async def get_film(film_id: int, session: AsyncSession = Depends(get_db_session)):
    repo = FilmRepository(session)
    film = await repo.get(film_id)
    if not film:
        raise HTTPException(status_code=404, detail="Film not found")
    return film


@router.get("/{film_id}/words", response_model=list[FilmWordRead])
async def get_film_words(film_id: int, session: AsyncSession = Depends(get_db_session)):
    film_repo = FilmRepository(session)
    if not await film_repo.get(film_id):
        raise HTTPException(status_code=404, detail="Film not found")

    word_repo = FilmWordRepository(session)
    return await word_repo.get_by_film_id(film_id)
