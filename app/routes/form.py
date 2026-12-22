from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.db.db_handler import get_db
from app.models.user import User
from app.viewmodels.form import SecretSantaFormRequest, SecretSantaFormResponse
from app.services.form import process_form_submission, process_form_modification

router = APIRouter(
    prefix="/api/v1/form",
    tags=["form"]
)

@router.post("/submit", response_model=SecretSantaFormResponse)
def submit_form(
    request: SecretSantaFormRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SecretSantaFormResponse:
    return process_form_submission(request, db, str(current_user.id))

@router.post("/modify", response_model=SecretSantaFormResponse)
def modify_form(
    request: SecretSantaFormRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SecretSantaFormResponse:
    return process_form_modification(request, db, str(current_user.id))
