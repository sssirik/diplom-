from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app.database import get_db
from app.models.models import Product, StockOperation, User
from app.schemas.schemas import ProductOut, StockInCreate, StockOpOut
from app.services.auth import get_current_user

router = APIRouter()

@router.get("/products", response_model=List[ProductOut])
def list_products(
    workspace_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Product)
    if workspace_id:
        q = q.filter(Product.workspace_id == workspace_id)
    elif current_user.role != "admin":
        q = q.filter(Product.workspace_id == current_user.workspace_id)
    return q.all()

@router.post("/in", status_code=201)
def stock_in(data: StockInCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    prod = db.query(Product).filter(Product.id == data.product_id).first()
    if not prod:
        return {"error": "Product not found"}
    prod.stock += data.qty
    op = StockOperation(
        product_id=data.product_id,
        op_type="in",
        qty=data.qty,
        price=data.price,
        note=data.note,
    )
    db.add(op)
    db.commit()
    return {"ok": True, "new_stock": prod.stock}

@router.get("/operations", response_model=List[StockOpOut])
def list_operations(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    ops = db.query(StockOperation).options(joinedload(StockOperation.product)).order_by(StockOperation.created_at.desc()).limit(200).all()
    result = []
    for op in ops:
        o = StockOpOut.model_validate(op)
        o.product_name = op.product.name if op.product else None
        result.append(o)
    return result
