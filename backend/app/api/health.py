from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session

from app import __version__
from app.db.session import get_session
from app.errors import AppError, ErrorCode

router = APIRouter()


class Health(BaseModel):
    status: str
    version: str
    database: str


@router.get("/health", response_model=Health)
def health(session: Annotated[Session, Depends(get_session)]) -> Health:
    try:
        session.exec(text("SELECT 1"))  # type: ignore[call-overload]
    except SQLAlchemyError as exc:
        raise AppError(ErrorCode.DATABASE_UNAVAILABLE) from exc
    return Health(status="ok", version=__version__, database="ok")
