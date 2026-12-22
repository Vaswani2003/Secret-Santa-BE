from typing import Literal, Optional
from pydantic import BaseModel, Field
from app.viewmodels.status import BaseResponseModel

class RegisterUserRequest(BaseModel):
    username: str
    email: str

class RegisyterUserResponse(BaseResponseModel):
    user_id: Optional[int]
    username: str
    email: Optional[str]

class SendEmail2FARequest(BaseModel):
    email: str

class SendEmail2FAResponse(BaseResponseModel):
    pass

class VerifyEmail2FARequest(BaseModel):
    email: str
    code: str = Field(pattern=r"^[0-9]{6}$")

class VerifyEmail2FAResponse(BaseResponseModel):
    access_token: Optional[str]
    token_type: Literal["bearer"] = "bearer"