from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.category import Category
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate


def _validate_category(db: Session, category_id: Optional[int]) -> None:
    if category_id is None:
        return
    if not db.query(Category).filter(Category.id == category_id).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Category does not exist")


def list_tasks_for_user(db: Session, user_id: int):
    return db.query(Task).filter(Task.user_id == user_id).order_by(Task.due_date).all()


def get_task_for_user(db: Session, task_id: int, user_id: int) -> Task:
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == user_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


def create_task(db: Session, data: TaskCreate, owner: User) -> Task:
    _validate_category(db, data.category_id)
    task = Task(
        title=data.title,
        description=data.description,
        status=data.status,
        due_date=data.due_date,
        category_id=data.category_id,
        user_id=owner.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(db: Session, task_id: int, data: TaskUpdate, owner: User) -> Task:
    task = get_task_for_user(db, task_id, owner.id)

    now = datetime.now(timezone.utc)
    due = task.due_date if task.due_date.tzinfo else task.due_date.replace(tzinfo=timezone.utc)

    if data.status is not None and data.status != task.status:
        if now > due:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Due date has passed; task status can no longer be changed",
            )
        task.status = data.status

    if data.category_id is not None:
        _validate_category(db, data.category_id)
        task.category_id = data.category_id
    if data.title is not None:
        task.title = data.title
    if data.description is not None:
        task.description = data.description
    if data.due_date is not None:
        task.due_date = data.due_date

    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int, owner: User) -> None:
    task = get_task_for_user(db, task_id, owner.id)
    db.delete(task)
    db.commit()
