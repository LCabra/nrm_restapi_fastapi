from datetime import datetime
from random import randrange
from typing import Annotated, Optional

from pydantic import BaseModel, EmailStr, conint

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserRead(BaseModel):
    id: int
    email: str
    password: str
    created_at: datetime

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class PostCreate(BaseModel):
    title: str
    description: str

class PostRead(BaseModel):
    id: int
    title: str
    description: str
    published: bool
    created_at: datetime
    user_id: int
    owner: UserRead

class PostUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    published: Optional[bool] = None


class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None


class Like(BaseModel):
    post_id: int
    dir: Annotated[int, conint(ge=0, le=1)]


class CommentCreate(BaseModel):
    content: str
    post_id: int


class CommentRead(BaseModel):
    id: int
    content: str
    created_at: datetime
    user_id: int
    post_id: int

    class Config:
        orm_mode = True
