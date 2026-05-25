from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db_session
from app.core.responses import success_response
from app.schemas.auth import AuthResponse, LoginRequest, RegisterRequest
from app.services.auth_service import AuthService


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    db: Annotated[Session, Depends(get_db_session)],
):
    result = AuthService(db).register(payload)
    serialized = AuthResponse.model_validate(result).model_dump(mode="json")
    return success_response(serialized, message="Usuário cadastrado com sucesso")


@router.post("/login")
def login(
    payload: LoginRequest,
    db: Annotated[Session, Depends(get_db_session)],
):
    result = AuthService(db).login(payload)
    serialized = AuthResponse.model_validate(result).model_dump(mode="json")
    return success_response(serialized, message="Login realizado com sucesso")
