from pydantic import BaseModel
from typing import List, Union
from app.viewmodels.status import BaseResponseModel

class QuestionResponsePair(BaseModel):
    question_id: str
    answer: Union[str, List[str]]


class SecretSantaFormRequest(BaseModel):
    responses: List[QuestionResponsePair]

class SecretSantaFormResponse(BaseResponseModel):
    user_id: str
