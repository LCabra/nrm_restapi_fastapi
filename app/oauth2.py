from fastapi import Depends, HTTPException, status
import jwt
from datetime import datetime, timedelta, timezone

from sqlmodel import Session, select

from app.database import get_session
from . import schemas, models
from fastapi.security import OAuth2PasswordBearer
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='login')

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
EXPIRATION_TIME = 30

def create_access_token(data: dict):

    to_encode = data.copy()
    expire = datetime.now() + timedelta(minutes=EXPIRATION_TIME)
    to_encode.update({"exp": expire})
    """
    {
    "users_id": 123,   
    "exp": datetime(...)    
    }

    """

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    # eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2Vyc19pZCI6MTIzLCJleHAiOjE3MjYxNzgzNzN9.Sz7t6T7M8...

    return encoded_jwt

def verify_access_token(token: str, credentials_exception):

    try:
        
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id: str = payload.get("users_id")

        if id is None:
            raise credentials_exception
        token_data = schemas.TokenData(id=id)
    except jwt.InvalidTokenError:
        raise credentials_exception

    return token_data

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_session)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})
    
    token = verify_access_token(token, credentials_exception)

    user = db.exec(select(models.User).where(models.User.id == token.id)).first()
    print(f"---------------------------------------user = {user}---------------------------------")
    return user
