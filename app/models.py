from datetime import datetime, timezone
from sqlmodel import Field, Relationship, SQLModel
from sqlalchemy import ForeignKey, Column
from sqlalchemy.orm import relationship


class Post(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(max_length=50, nullable=False)
    description: str = Field(max_length=200, nullable=False)
    published: bool = Field(default=True, nullable=False)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), nullable=False
    )
    user_id: int = Field(foreign_key="users.id", nullable=False)

    owner: "User" = Relationship()

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(max_length=100, nullable=False, unique=True)
    password: str = Field(max_length=100, nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Like(SQLModel, table=True):
    __tablename__ = "likes"
    user_id: int = Field(foreign_key="users.id", ondelete="CASCADE", primary_key=True)
    post_id: int = Field(foreign_key="post.id", ondelete="CASCADE", primary_key=True)


class Comment(SQLModel, table=True):
    __tablename__ = "comments"
    id: int | None = Field(default=None, primary_key=True)
    content: str = Field(max_length=200, nullable=False)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), nullable=False
    )

    user_id: int = Field(foreign_key="users.id", nullable=False)
    post_id: int = Field(foreign_key="post.id", nullable=False)

    user: "User" = Relationship()
    post: "Post" = Relationship()
