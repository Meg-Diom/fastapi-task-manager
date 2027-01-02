from fastapi import HTTPException, Depends, status, APIRouter
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from app.dependencies import get_db
from app import models, schemas
from app.oauth2 import get_current_user, create_access_token
from app.security import password_hash, password_verify


router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
  existing_name = db.query(models.User).filter(models.User.username == user.username).first()
  if existing_name:
    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"User with username {user.username} already exists!")
  existing_email = db.query(models.User).filter(models.User.email == user.email).first()
  if existing_email:
    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"User with email {user.email} already exist!")
  hashed_password = password_hash(user.password)
  new_user = models.User(username = user.username, email = user.email, password = hashed_password)
  db.add(new_user)
  db.commit()
  db.refresh(new_user)
  return new_user


@router.post("/login", response_model=schemas.Token)
def user_login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
  find_user = db.query(models.User).filter(models.User.username == user_credentials.username).first()
  if find_user is None:
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Username or Password!")
  if not password_verify(user_credentials.password, find_user.password):
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Username or Password")
  #check_account = db.query(models.User).filter(models.User.is_active == True).first()
  if not find_user.is_active:
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is Inactive")
  access_token = create_access_token(data={"user_id": find_user.user_id})
  return {
    "access_token": access_token,
    "token_type": "Bearer"
  }

@router.get("/me", response_model=schemas.UserResponse)
def my_info(current_user: models.User = Depends(get_current_user)):
  return current_user