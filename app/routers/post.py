from typing import List, Optional
from ..database import get_session
from fastapi import Depends, HTTPException, Response, status, APIRouter
from sqlmodel import Session, select
from .. import utils
from .. import oauth2
from ..models import Post, User
from ..schemas import PostCreate, PostRead, PostUpdate

router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)

@router.get("/")
def get_posts(db: Session = Depends(get_session), limit: int = 10, search: Optional[str] = ""):
    print(limit)
    posts = db.exec(select(Post).where(Post.title.contains(search)).limit(limit)).all()
    return posts


@router.get("/{id}", response_model=PostRead)
def get_one_post(id: int, db: Session = Depends(get_session)):
    post = db.exec(select(Post).where(Post.id == id)).first()

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, 
        detail=f"post with id:{id} was not found")

    return post


@router.post("/create", status_code=status.HTTP_201_CREATED, response_model=PostRead)
def create_post(post: PostCreate, db:Session = Depends(get_session), current_user: int = Depends(oauth2.get_current_user)):
    
    print(current_user.id)
    new_post = Post(user_id=current_user.id, **post.model_dump())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_session), current_user: int = Depends(oauth2.get_current_user)):
    post = db.get(Post, id)
    if post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"post with id {id} was not found")

    if post.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authoritzed to perform requested action")
    db.delete(post)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{id}", response_model = PostUpdate)
def update_post(id: int, new_post: PostUpdate, db:Session = Depends(get_session), current_user: int = Depends(oauth2.get_current_user)):

    post = db.get(Post, id)

    if post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"post with id {id} was not found")
    
    if post.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authoritzed to perform requested action")

    updates = new_post.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(post, field, value)

    db.add(post)
    db.commit()
    db.refresh(post)
    return post