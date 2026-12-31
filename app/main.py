from fastapi import FastAPI
from app.routers import auth, tasks
from app.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title = "Task Management API", description = "A REST API for managing tasks and users.", version = "0.1.0")

app.include_router(auth.router)
app.include_router(tasks.router)

@app.get("/")
def root():
  return {
    "message": "Welcome to the Task Management API"
  }