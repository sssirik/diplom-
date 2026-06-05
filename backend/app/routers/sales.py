from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import date, timedelta
from app.database import get_db
from app.models.models import Sale, SaleItem, Client, Product, Service, Subscription, User
from app.schemas.schemas import SaleCreate, SaleOut
from app.services.auth import get_current_user

router = APIRouter()

def enrich_sale(s):
    out = SaleOut.model_validate(s)
    out.client_name  = s.client.fio  if s.client  else None
    out.cashier_name = s.cashier.fio if s.cashier else None
    return out

@router.get("")
@router.get("/")
def list_sales(
    workspace_id: Optional[int] = None,
    q: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Sale).options(
        joinedload(Sale.client), joinedload(Sale.cashier), joinedload(Sale.items)
    )
    if workspace_id:
        query = query.filter(Sale.workspace_id == workspace_id)
    elif current_user.role != "admin":
        query = query.filter(Sale.workspace_id == current_user.workspace_id)
    return [enrich_sale(s) for s in query.order_by(Sale.created_at.desc()).all()]

@router.post("")
@router.post("/")
def create_sale(data: SaleCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    client = db.query(Client).filter(Client.id == data.client_id).first()
    if not client:
        raise HTTPException(404, "Клиент не найден")

    promo_discounts = {"FIT10": 0.10, "FIT20": 0.20, "NEW15": 0.15}
    disc = data.discount_pct / 100
    if data.promo_code and data.promo_code.upper() in promo_discounts:
        disc = max(disc, promo_discounts[data.promo_code.upper()])

    total = sum(item.price * item.qty * (1 - disc) for item in data.items)

    sale = Sale(
        workspace_id=data.workspace_id,
        client_id=data.client_id,
        cashier_id=current_user.id,
        total_amount=round(total, 2),
        discount_pct=disc * 100,
        promo_code=data.promo_code,
        status="completed",
    )
    db.add(sale)
    db.flush()

    for item_data in data.items:
        item = SaleItem(
            sale_id=sale.id,
            product_id=item_data.product_id,
            service_id=item_data.service_id,
            name=item_data.name,
            price=item_data.price,
            qty=item_data.qty,
        )
        db.add(item)
        if item_data.product_id:
            prod = db.query(Product).filter(Product.id == item_data.product_id).first()
            if prod:
                prod.stock = max(0, prod.stock - item_data.qty)
        if item_data.service_id:
            svc = db.query(Service).filter(Service.id == item_data.service_id).first()
            if svc and svc.months > 0:
                start = date.today()
                end = start + timedelta(days=svc.months * 30)
                db.add(Subscription(
                    client_id=data.client_id,
                    service_id=svc.id,
                    start_date=start,
                    end_date=end,
                    status="active",
                ))

    db.commit()
    db.refresh(sale)
    return enrich_sale(sale)

@router.post("/{sale_id}/cancel")
def cancel_sale(sale_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    sale = db.query(Sale).filter(Sale.id == sale_id).first()
    if not sale:
        raise HTTPException(404, "Продажа не найдена")
    if sale.status != "completed":
        raise HTTPException(400, "Продажа уже отменена")
    sale.status = "cancelled"
    for item in sale.items:
        if item.product_id:
            prod = db.query(Product).filter(Product.id == item.product_id).first()
            if prod:
                prod.stock += item.qty
    db.commit()
    return {"ok": True}

@router.get("/services")
def list_services(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    svcs = db.query(Service).all()
    return [{"id": s.id, "name": s.name, "price": s.price, "months": s.months, "sub_type": s.sub_type} for s in svcs]