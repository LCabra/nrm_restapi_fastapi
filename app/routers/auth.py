from fastapi import APIRouter, Depends, status, HTTPException, Response
from sqlmodel import Session, select
from ..database import get_session
from ..schemas import UserLogin, UserRead
from ..models import User
from .. import utils, oauth2, schemas
from fastapi.security.oauth2 import OAuth2PasswordRequestForm

router = APIRouter(
    tags=["Authentication"]
)

@router.post('/login', response_model=schemas.Token)
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_session)):
    user = db.exec(select(User).where(User.email == user_credentials.username)).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Invalid Credentials",
        )
    
    if not utils.verify(user_credentials.password, user.password):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials...Again")
    
    access_token = oauth2.create_access_token(data = {"users_id": user.id})

    return {"access_token" : access_token, "token_type": "bearer"}
    
