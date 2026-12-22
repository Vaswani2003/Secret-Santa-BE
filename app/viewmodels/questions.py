from pydantic import BaseModel

from app.viewmodels.status import BaseResponseModel


class QuestionResponse(BaseModel):
    id: str
    label: str
    type: str
    required: bool
    placeholder: str | None
    options: list[str] | None
    active: bool

class QuestionListResponse(BaseResponseModel):
    questions: list[QuestionResponse]