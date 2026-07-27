from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus
from app.models.user import User


def list_all_tasks(
    db: Session,
    user_id: Optional[int] = None,
    status: Optional[TaskStatus] = None,
    due_before: Optional[datetime] = None,
    due_after: Optional[datetime] = None,
):
    query = db.query(Task).join(User, Task.user_id == User.id)

    if user_id is not None:
        query = query.filter(Task.user_id == user_id)
    if status is not None:
        query = query.filter(Task.status == status)
    if due_before is not None:
        query = query.filter(Task.due_date <= due_before)
    if due_after is not None:
        query = query.filter(Task.due_date >= due_after)

    return query.order_by(Task.due_date).all()
