from ..database import get_session
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlmodel import Session, select
from .. import utils
from ..models import Post, User
from ..schemas import UserCreate, UserRead, UserUpdate

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/")
def get_users(db: Session = Depends(get_session)):
    users = db.exec(select(User)).all()
    return users


@router.get("/{id}")
def get_user(id: int, db: Session = Depends(get_session)):
    user = db.get(User, id)
    if user == None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {id} was not found",
        )
    return user


@router.post("/create", status_code=status.HTTP_201_CREATED, response_model=UserRead)
def create_user(user: UserCreate, db: Session = Depends(get_session)):

    hashed_password = utils.hash(user.password)
    user.password = hashed_password

    new_user = User(**user.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.delete("/{id}")
def delete_user(id: int, db: Session = Depends(get_session)):
    user = db.get(User, id)

    if user == None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {id} was not found",
        )

    db.delete(user)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{id}", response_model=UserUpdate)
def update_user(id: int, new_user: UserUpdate, db: Session = Depends(get_session)):
    user = db.get(User, id)
    if user == None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {id} was not found",
        )
    updates = new_user.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(user, field, value)

    db.add(user)
    db.commit()
    db.refresh(user)
    return user
