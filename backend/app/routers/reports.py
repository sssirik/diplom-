from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.database import get_db
from app.models.models import Sale, SaleItem, Client, Subscription, User
from app.services.auth import get_current_user

router = APIRouter()

@router.get("/dashboard")
def dashboard(workspace_id: Optional[int] = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    wid = workspace_id or (None if current_user.role == "admin" else current_user.workspace_id)
    q = db.query(Sale).filter(Sale.status == "completed")
    if wid:
        q = q.filter(Sale.workspace_id == wid)
    all_sales = q.all()
    total_rev = sum(s.total_amount for s in all_sales)
    active_subs = db.query(Subscription).filter(Subscription.status == "active").count()
    return {
        "total_revenue": round(total_rev, 2),
        "total_sales": len(all_sales),
        "active_subscriptions": active_subs,
        "avg_check": round(total_rev / len(all_sales), 2) if all_sales else 0,
    }

@router.get("/sales-by-club")
def sales_by_club(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    from app.models.models import Workspace
    rows = db.query(Workspace.name, func.sum(Sale.total_amount)).join(
        Sale, Sale.workspace_id == Workspace.id
    ).filter(Sale.status == "completed").group_by(Workspace.id).all()
    return [{"club": r[0], "revenue": round(r[1] or 0, 2)} for r in rows]

@router.get("/abc")
def abc_analysis(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    rows = db.query(SaleItem.name, func.sum(SaleItem.price * SaleItem.qty)).group_by(SaleItem.name).all()
    items = sorted([{"name": r[0], "revenue": round(r[1] or 0, 2)} for r in rows], key=lambda x: -x["revenue"])
    total = sum(i["revenue"] for i in items)
    cum = 0
    for item in items:
        cum += item["revenue"]
        pct = cum / total * 100 if total else 0
        item["share_pct"] = round(item["revenue"] / total * 100, 1) if total else 0
        item["group"] = "A" if pct <= 80 else "B" if pct <= 95 else "C"
    return items
