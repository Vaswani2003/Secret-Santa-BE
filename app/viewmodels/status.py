from enum import Enum
from fastapi import status
from pydantic import BaseModel

class ResponseStatus(str, Enum):
    SUCCESS = status.HTTP_200_OK
    BAD_REQUEST = status.HTTP_400_BAD_REQUEST
    NOT_FOUND = status.HTTP_404_NOT_FOUND
    SERVER_ERROR = status.HTTP_500_INTERNAL_SERVER_ERROR

class BaseResponseModel(BaseModel):
    status_code: ResponseStatus
    message: str