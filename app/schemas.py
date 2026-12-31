from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime



class UserCreate(BaseModel):
  username: str
  email: EmailStr
  password: str

class UserResponse(BaseModel):
  user_id: int
  username: str
  email: EmailStr
  is_active: bool
  created_at: datetime

  model_config = ConfigDict(from_attributes=True)

class TaskCreate(BaseModel):
  title: str
  description: str | None = None

class TaskResponse(BaseModel):
  task_id: int
  title: str
  description: str | None
  completed: bool
  owner: UserResponse
  created_at: datetime
  last_modified: datetime

  model_config = ConfigDict(from_attributes=True)

class TaskReplace(BaseModel):
  title: str
  description: str | None = None
  completed: bool

class TaskUpdate(BaseModel):
  title: str | None = None
  description: str | None = None
  completed: bool | None = None

class TokenData(BaseModel):
  user_id: int
  model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
  access_token: str
  token_type: str