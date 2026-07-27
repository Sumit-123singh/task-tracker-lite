from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.controllers import task_controller
from app.core.dependencies import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate, TaskOut

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


@router.get("/", response_model=List[TaskOut])
def list_my_tasks(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return task_controller.list_tasks_for_user(db, current_user.id)


@router.post("/", response_model=TaskOut, status_code=201)
def create_task(data: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return task_controller.create_task(db, data, current_user)


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return task_controller.get_task_for_user(db, task_id, current_user.id)


@router.put("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return task_controller.update_task(db, task_id, data, current_user)


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task_controller.delete_task(db, task_id, current_user)
    return None
