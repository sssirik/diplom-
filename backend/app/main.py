from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import auth, clients, sales, stock, reports, users
from app import seed

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ФитнессОн АИС",
    description="Автоматизированная информационная система учёта товаров и услуг ООО «ФитнессОн»",
    version="1.0.0",
    redirect_slashes=False,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,    prefix="/api/auth",    tags=["Аутентификация"])
app.include_router(users.router,   prefix="/api/users",   tags=["Пользователи"])
app.include_router(clients.router, prefix="/api/clients", tags=["Клиенты"])
app.include_router(sales.router,   prefix="/api/sales",   tags=["Продажи"])
app.include_router(stock.router,   prefix="/api/stock",   tags=["Склад"])
app.include_router(reports.router, prefix="/api/reports", tags=["Отчёты"])

@app.on_event("startup")
def on_startup():
    seed.run()

@app.get("/")
def root():
    return {"message": "ФитнессОн АИС v1.0.0", "docs": "/docs"}