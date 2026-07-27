from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.controllers import admin_controller
from app.core.dependencies import require_admin
from app.database import get_db
from app.models.task import TaskStatus
from app.schemas.task import TaskAdminOut

router = APIRouter(prefix="/api/admin", tags=["Admin Dashboard"])


@router.get("/tasks", response_model=List[TaskAdminOut])
def admin_list_tasks(
    user_id: Optional[int] = Query(None, description="Filter by task owner's user id"),
    status: Optional[TaskStatus] = Query(None, description="Filter by task status"),
    due_before: Optional[datetime] = Query(None, description="Only tasks due on/before this datetime"),
    due_after: Optional[datetime] = Query(None, description="Only tasks due on/after this datetime"),
    db: Session = Depends(get_db),
    _=Depends(require_admin),
):
    tasks = admin_controller.list_all_tasks(db, user_id, status, due_before, due_after)
    return [
        TaskAdminOut(
            **{k: v for k, v in t.__dict__.items() if not k.startswith("_")},
            owner_name=t.owner.name,
            owner_email=t.owner.email,
        )
        for t in tasks
    ]
