from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.controllers import category_controller
from app.core.dependencies import get_current_user, require_admin
from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryUpdate, CategoryOut

router = APIRouter(prefix="/api/categories", tags=["Categories"])


@router.get("/", response_model=List[CategoryOut])
def list_categories(db: Session = Depends(get_db), _=Depends(get_current_user)):
    """Any authenticated user can view categories, so normal users can
    assign tasks to them. Only admins can create/update/delete (below)."""
    return category_controller.list_categories(db)


@router.post("/", response_model=CategoryOut, status_code=201)
def create_category(data: CategoryCreate, db: Session = Depends(get_db), _=Depends(require_admin)):
    return category_controller.create_category(db, data)


@router.put("/{category_id}", response_model=CategoryOut)
def update_category(category_id: int, data: CategoryUpdate, db: Session = Depends(get_db), _=Depends(require_admin)):
    return category_controller.update_category(db, category_id, data)


@router.delete("/{category_id}", status_code=204)
def delete_category(category_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    category_controller.delete_category(db, category_id)
    return None
