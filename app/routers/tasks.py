from fastapi import HTTPException, Depends, status, APIRouter, Query
from sqlalchemy.orm import Session
from typing import List
from app.dependencies import get_db
from app import models, schemas
from app.oauth2 import get_current_user

router = APIRouter(prefix="/tasks", tags=["Tasks Management"])

@router.post("/", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
  get_tasks = models.Task(title=task.title, description=task.description, owner=current_user)
  db.add(get_tasks)
  db.commit()
  db.refresh(get_tasks)
  return get_tasks

@router.get("/", response_model=List[schemas.TaskResponse], status_code=status.HTTP_200_OK)
def get_all_task(completed: bool | None  = None, limit: int = Query(default=10, ge=1, le=100), skip: int = Query(default=0, ge=0), db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
  query = db.query(models.Task).filter(models.Task.owner_id == current_user.user_id)
  if completed is not None:
    query = query.filter(models.Task.completed == completed)
  all_tasks = query.offset(skip).limit(limit).all()
  return all_tasks

@router.get("/{task_id}", response_model=schemas.TaskResponse, status_code=status.HTTP_200_OK)
def get_task(task_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
  task = db.query(models.Task).filter(models.Task.task_id == task_id, models.Task.owner_id == current_user.user_id).first()
  if task is None:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
  return task

@router.put("/{task_id}", response_model=schemas.TaskResponse, status_code=status.HTTP_200_OK)
def update_task(task_id: int, updated_task: schemas.TaskReplace, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
  task_query = db.query(models.Task).filter(models.Task.task_id == task_id, models.Task.owner == current_user)
  task = task_query.first()
  if task is None:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task was not found!")
  task_query.update(updated_task.model_dump(), synchronize_session=False)
  db.commit()
  db.refresh(task)
  return task 

@router.patch("/{task_id}", response_model=schemas.TaskResponse, status_code=status.HTTP_200_OK)
def update_field(task_id: int, updated_task: schemas.TaskUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
  field_query = db.query(models.Task).filter(models.Task.task_id == task_id, models.Task.owner == current_user).first()
  if field_query is None:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task was not found!")
  update_data = updated_task.model_dump(exclude_unset=True)
  for key, value in update_data.items():
    setattr(field_query, key, value)
  db.commit()
  db.refresh(field_query)
  return field_query

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
  delete_query = db.query(models.Task).filter(models.Task.task_id == task_id, models.Task.owner == current_user)
  task = delete_query.first()
  if task is None:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task was not found!")
  db.delete(task)
  db.commit()
  return None