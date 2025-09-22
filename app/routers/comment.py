from typing import List
from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from sqlalchemy import select
from sqlmodel import delete


from .. import schemas, database, models, oauth2

router = APIRouter(prefix="/comment", tags=["Comments"])


@router.post("/", response_model=schemas.CommentRead, status_code=status.HTTP_201_CREATED)
def comment(comment: schemas.CommentCreate,
            db:database.Session = Depends(database.get_session), 
            current_user: int = Depends(oauth2.get_current_user)):

    new_comment = models.Comment(
        content=comment.content,
        post_id=comment.post_id,
        user_id=current_user.id
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    return new_comment


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    id: int,
    db: database.Session = Depends(database.get_session),
    current_user: int = Depends(oauth2.get_current_user),
):
    find_comment = db.get(models.Comment, id)

    if find_comment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Comment with id: {id} was not found",
        )

    if find_comment.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this comment",
        )

    db.delete(find_comment)
    db.commit()
