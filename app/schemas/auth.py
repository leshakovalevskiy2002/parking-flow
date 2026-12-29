from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Annotated[UUID, Field(validation_alias="sub")]


class RefreshTokenData(TokenData):
    jti: UUID
    family_id: UUID


class AuthRefreshRequest(BaseModel):
    refresh_token: str
