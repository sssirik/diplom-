from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import date, timedelta
from app.database import get_db
from app.models.models import Client, Subscription, Service, User
from app.schemas.schemas import ClientCreate, ClientOut, SubscriptionOut, FreezeIn
from app.services.auth import get_current_user

router = APIRouter()

def enrich_sub(sub):
    out = SubscriptionOut.model_validate(sub)
    out.service_name = sub.service.name if sub.service else None
    return out

def enrich_client(c):
    out = ClientOut.model_validate(c)
    out.subscriptions = [enrich_sub(s) for s in c.subscriptions]
    return out

@router.get("")
@router.get("/")
def list_clients(
    workspace_id: Optional[int] = None,
    q: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Client).options(
        joinedload(Client.subscriptions).joinedload(Subscription.service)
    ).filter(Client.is_deleted == False)
    if workspace_id:
        query = query.filter(Client.workspace_id == workspace_id)
    elif current_user.role != "admin":
        query = query.filter(Client.workspace_id == current_user.workspace_id)
    if q:
        query = query.filter(
            Client.fio.ilike(f"%{q}%") | Client.phone.ilike(f"%{q}%")
        )
    return [enrich_client(c) for c in query.all()]

@router.get("/{client_id}")
def get_client(client_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    c = db.query(Client).options(
        joinedload(Client.subscriptions).joinedload(Subscription.service)
    ).filter(Client.id == client_id, Client.is_deleted == False).first()
    if not c:
        raise HTTPException(404, "Клиент не найден")
    return enrich_client(c)

@router.post("")
@router.post("/")
def create_client(data: ClientCreate, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    existing = db.query(Client).filter(Client.phone == data.phone).first()
    if existing:
        raise HTTPException(400, "Клиент с таким телефоном уже существует")
    c = Client(**data.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return enrich_client(c)

@router.patch("/{client_id}")
def update_client(client_id: int, data: dict, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    c = db.query(Client).filter(Client.id == client_id).first()
    if not c:
        raise HTTPException(404, "Клиент не найден")
    for k, v in data.items():
        if hasattr(c, k):
            setattr(c, k, v)
    db.commit()
    db.refresh(c)
    return enrich_client(c)

@router.delete("/{client_id}")
def delete_client(client_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    c = db.query(Client).filter(Client.id == client_id).first()
    if not c:
        raise HTTPException(404, "Клиент не найден")
    c.is_deleted = True
    db.commit()
    return {"ok": True}

@router.post("/{client_id}/subscriptions/{sub_id}/freeze")
def freeze_subscription(
    client_id: int, sub_id: int, data: FreezeIn,
    db: Session = Depends(get_db), _: User = Depends(get_current_user)
):
    sub = db.query(Subscription).filter(
        Subscription.id == sub_id, Subscription.client_id == client_id
    ).first()
    if not sub:
        raise HTTPException(404, "Абонемент не найден")
    if sub.status != "active":
        raise HTTPException(400, "Можно заморозить только активный абонемент")
    sub.status = "frozen"
    sub.frozen_days += data.days
    if sub.end_date:
        sub.end_date = sub.end_date + timedelta(days=data.days)
    db.commit()
    return {"ok": True, "new_end_date": str(sub.end_date), "frozen_days": sub.frozen_days}

@router.post("/{client_id}/subscriptions/{sub_id}/unfreeze")
def unfreeze_subscription(
    client_id: int, sub_id: int,
    db: Session = Depends(get_db), _: User = Depends(get_current_user)
):
    sub = db.query(Subscription).filter(
        Subscription.id == sub_id, Subscription.client_id == client_id
    ).first()
    if not sub or sub.status != "frozen":
        raise HTTPException(400, "Абонемент не заморожен")
    sub.status = "active"
    db.commit()
    return {"ok": True}