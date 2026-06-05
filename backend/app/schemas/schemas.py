from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import date, datetime


class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    fio: str
    role: str
    workspace_id: int
    workspace_name: str


class UserOut(BaseModel):
    id: int
    fio: str
    email: str
    role: str
    workspace_id: int
    class Config: from_attributes = True


# ── Clients ────────────────────────────────────────────────────────────────
class SubscriptionOut(BaseModel):
    id: int
    service_id: int
    start_date: Optional[date]
    end_date: Optional[date]
    status: str
    frozen_days: int
    service_name: Optional[str] = None
    class Config: from_attributes = True

class ClientCreate(BaseModel):
    fio: str
    phone: str
    email: Optional[str] = None
    birth_date: Optional[date] = None
    workspace_id: int

class ClientOut(BaseModel):
    id: int
    fio: str
    phone: str
    email: Optional[str]
    birth_date: Optional[date]
    workspace_id: int
    subscriptions: List[SubscriptionOut] = []
    class Config: from_attributes = True


# ── Products ───────────────────────────────────────────────────────────────
class ProductOut(BaseModel):
    id: int
    name: str
    category: Optional[str]
    price: float
    stock: int
    workspace_id: int
    class Config: from_attributes = True


# ── Services ───────────────────────────────────────────────────────────────
class ServiceOut(BaseModel):
    id: int
    name: str
    price: float
    months: int
    sub_type: Optional[str]
    class Config: from_attributes = True


# ── Sales ──────────────────────────────────────────────────────────────────
class SaleItemIn(BaseModel):
    product_id: Optional[int] = None
    service_id: Optional[int] = None
    name: str
    price: float
    qty: int = 1

class SaleCreate(BaseModel):
    client_id: int
    workspace_id: int
    items: List[SaleItemIn]
    promo_code: Optional[str] = None
    discount_pct: float = 0

class SaleItemOut(BaseModel):
    id: int
    name: str
    price: float
    qty: int
    class Config: from_attributes = True

class SaleOut(BaseModel):
    id: int
    client_id: int
    client_name: Optional[str] = None
    cashier_name: Optional[str] = None
    created_at: datetime
    total_amount: float
    discount_pct: float
    promo_code: Optional[str]
    status: str
    items: List[SaleItemOut] = []
    workspace_id: int
    class Config: from_attributes = True


# ── Stock ──────────────────────────────────────────────────────────────────
class StockInCreate(BaseModel):
    product_id: int
    qty: int
    price: Optional[float] = None
    note: Optional[str] = None

class StockOpOut(BaseModel):
    id: int
    product_id: int
    product_name: Optional[str] = None
    op_type: str
    qty: int
    price: Optional[float]
    note: Optional[str]
    created_at: datetime
    class Config: from_attributes = True


# ── Subscription freeze ────────────────────────────────────────────────────
class FreezeIn(BaseModel):
    days: int
    reason: Optional[str] = None


# ── Workspaces ─────────────────────────────────────────────────────────────
class WorkspaceOut(BaseModel):
    id: int
    name: str
    city: Optional[str]
    address: Optional[str]
    class Config: from_attributes = True
