from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Workspace(Base):
    __tablename__ = "workspaces"
    id   = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    city = Column(String(80))
    address = Column(String(200))
    users    = relationship("User",       back_populates="workspace")
    clients  = relationship("Client",     back_populates="workspace")
    products = relationship("Product",    back_populates="workspace")


class User(Base):
    __tablename__ = "users"
    id           = Column(Integer, primary_key=True, index=True)
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=False)
    fio          = Column(String(150), nullable=False)
    email        = Column(String(120), unique=True, index=True)
    hashed_pass  = Column(String(200), nullable=False)
    role         = Column(String(20), default="cashier")  # admin | manager | cashier
    is_active    = Column(Boolean, default=True)
    workspace    = relationship("Workspace", back_populates="users")
    sales        = relationship("Sale", back_populates="cashier")
    logs         = relationship("Log",  back_populates="user")


class Client(Base):
    __tablename__ = "clients"
    id           = Column(Integer, primary_key=True, index=True)
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=False)
    fio          = Column(String(150), nullable=False)
    phone        = Column(String(25), unique=True, index=True)
    email        = Column(String(120))
    birth_date   = Column(Date)
    is_deleted   = Column(Boolean, default=False)
    created_at   = Column(DateTime, server_default=func.now())
    workspace     = relationship("Workspace",    back_populates="clients")
    subscriptions = relationship("Subscription", back_populates="client")
    sales         = relationship("Sale",         back_populates="client")


class Product(Base):
    __tablename__ = "products"
    id           = Column(Integer, primary_key=True, index=True)
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=False)
    name         = Column(String(200), nullable=False)
    category     = Column(String(80))
    price        = Column(Float, nullable=False)
    stock        = Column(Integer, default=0)
    workspace    = relationship("Workspace",      back_populates="products")
    stock_ops    = relationship("StockOperation", back_populates="product")


class Service(Base):
    __tablename__ = "services"
    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(200), nullable=False)
    price       = Column(Float, nullable=False)
    months      = Column(Integer, default=0)  # 0 = not subscription
    sub_type    = Column(String(40))          # "annual"|"semi"|"monthly"|"pt"|"group"|"spa"


class Subscription(Base):
    __tablename__ = "subscriptions"
    id           = Column(Integer, primary_key=True, index=True)
    client_id    = Column(Integer, ForeignKey("clients.id"), nullable=False)
    service_id   = Column(Integer, ForeignKey("services.id"), nullable=False)
    start_date   = Column(Date)
    end_date     = Column(Date)
    status       = Column(String(20), default="active")  # active|frozen|expired
    frozen_days  = Column(Integer, default=0)
    client  = relationship("Client",  back_populates="subscriptions")
    service = relationship("Service")


class Sale(Base):
    __tablename__ = "sales"
    id           = Column(Integer, primary_key=True, index=True)
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=False)
    client_id    = Column(Integer, ForeignKey("clients.id"),    nullable=False)
    cashier_id   = Column(Integer, ForeignKey("users.id"),      nullable=False)
    created_at   = Column(DateTime, server_default=func.now())
    total_amount = Column(Float, nullable=False)
    discount_pct = Column(Float, default=0)
    promo_code   = Column(String(40))
    status       = Column(String(20), default="completed")
    client  = relationship("Client", back_populates="sales")
    cashier = relationship("User",   back_populates="sales")
    items   = relationship("SaleItem", back_populates="sale", cascade="all, delete-orphan")


class SaleItem(Base):
    __tablename__ = "sale_items"
    id         = Column(Integer, primary_key=True, index=True)
    sale_id    = Column(Integer, ForeignKey("sales.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=True)
    name       = Column(String(200))
    price      = Column(Float)
    qty        = Column(Integer, default=1)
    sale    = relationship("Sale", back_populates="items")
    product = relationship("Product", foreign_keys=[product_id])
    service = relationship("Service", foreign_keys=[service_id])


class StockOperation(Base):
    __tablename__ = "stock_operations"
    id           = Column(Integer, primary_key=True, index=True)
    product_id   = Column(Integer, ForeignKey("products.id"), nullable=False)
    op_type      = Column(String(10))  # "in" | "out"
    qty          = Column(Integer, nullable=False)
    price        = Column(Float)
    note         = Column(String(300))
    created_at   = Column(DateTime, server_default=func.now())
    product = relationship("Product", back_populates="stock_ops")


class Log(Base):
    __tablename__ = "logs"
    id        = Column(Integer, primary_key=True, index=True)
    user_id   = Column(Integer, ForeignKey("users.id"), nullable=False)
    action    = Column(String(80))
    object    = Column(String(200))
    ip        = Column(String(40))
    ts        = Column(DateTime, server_default=func.now())
    user = relationship("User", back_populates="logs")
