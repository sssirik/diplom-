from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import User, Workspace
from app.schemas.schemas import UserOut, WorkspaceOut
from app.services.auth import get_current_user
from typing import List

router = APIRouter()

@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/workspaces", response_model=List[WorkspaceOut])
def workspaces(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Workspace).all()
