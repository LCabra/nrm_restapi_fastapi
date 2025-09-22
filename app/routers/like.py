from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from sqlalchemy import select
from sqlmodel import delete

from .. import schemas, database, models, oauth2

router = APIRouter(
    prefix="/like",
    tags=["Likes"]
)


@router.post("/", status_code=status.HTTP_201_CREATED)
def like(
    like: schemas.Like,
    db: database.Session = Depends(database.get_session),
    current_user: int = Depends(oauth2.get_current_user),
):
    like_query = select(models.Like).where(
        models.Like.post_id == like.post_id, models.Like.user_id == current_user.id
    )
    found_like = db.exec(like_query).first()

    if like.dir == 1:
        if found_like:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"User {current_user.id} already liked the post {like.post_id}",
            )
        new_like = models.Like(post_id=like.post_id, user_id=current_user.id)
        db.add(new_like)
        db.commit()
        return {"message": "Successfully added like"}

    else:
        if not found_like:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Like does not exist"
            )
        # ✅ directly delete without loading object
        db.exec(
            delete(models.Like).where(
                models.Like.post_id == like.post_id,
                models.Like.user_id == current_user.id,
            )
        )
        db.commit()

    return {"message": "Successfully deleted like"}
