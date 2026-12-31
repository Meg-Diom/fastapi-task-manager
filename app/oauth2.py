from jose import JWTError, jwt
import os
from fastapi import HTTPException, status, Depends
from sqlalchemy.orm import Session
from fastapi.security.oauth2 import OAuth2PasswordBearer
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from app.schemas import TokenData
from app import models
from app.dependencies import get_db


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
TOKEN_EXPIRATION_TIME = int(os.getenv("TOKEN_EXPIRATIOM_TIME", "60"))
if not SECRET_KEY:
  raise ValueError("SECRET_KEY is not configured")

def create_access_token(data: dict):
  to_encode = data.copy()
  expire = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRATION_TIME)
  to_encode.update({"exp": expire})

  encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
  return encoded_jwt

def verify_access_token(token, credentials_exception):
  try:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    user_id = payload.get("user_id")
    if user_id is None:
      raise credentials_exception
    token_data = TokenData(user_id = user_id)
  except JWTError:
    raise credentials_exception
  return token_data

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
  credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Could not verify Credentials", headers={"WWW-Authenticate": "Bearer"})
  token_data = verify_access_token(token, credentials_exception)
  current_user = db.query(models.User).filter(models.User.user_id == token_data.user_id).first()
  if current_user is None:
    raise credentials_exception
  return current_user