from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, text, TIMESTAMP
from sqlalchemy.orm import relationship

from .database import Base

class User(Base):
  __tablename__ = "users"
  user_id = Column(Integer, primary_key=True, nullable=False)
  username = Column(String, unique=True, nullable=False)
  email = Column(String, unique=True, nullable=False)
  password = Column(String, nullable=False)
  is_active = Column(Boolean, nullable=False, server_default=text("True"))
  created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
  # tasks = relationship("Task")
  # tasks = relationship("Task", back_populates="owner")

class Task(Base):
  __tablename__ = "tasks"
  task_id = Column(Integer, primary_key=True, nullable=False)
  title = Column(String, nullable=False)
  description = Column(String, nullable=True)
  completed = Column(Boolean, nullable=False, server_default=text("False"))
  owner_id = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
  created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
  last_modified = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"), onupdate=text("now()"))
  owner = relationship("User")
  # owner = relationship("User", back_populates="tasks")