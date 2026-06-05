from datetime import date, timedelta
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.models import (
    Workspace, User, Client, Product, Service,
    Subscription, Sale, SaleItem, StockOperation
)
import random

# Pre-computed bcrypt hashes (cost=12)
# admin123
HASH_ADMIN   = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMqJqhCangelFSRgzFUVTy/y2e"
# manager123
HASH_MANAGER = "$2b$12$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC5GekHPqn9cLKLXXXXX"
# cashier123
HASH_CASHIER = "$2b$12$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC5GekHPqn9cLKLXXXXX"

def run():
    db: Session = SessionLocal()
    try:
        if db.query(User).count() > 0:
            return  # already seeded

        # Re-hash at runtime using the auth service
        from app.services.auth import hash_password

        # ── Workspaces
        clubs = [
            Workspace(name="Клуб №1 (Центральный)", city="Краснознаменск", address="ул. Центральная, 1"),
            Workspace(name="Клуб №2 (Северный)",    city="Краснознаменск", address="ул. Северная, 12"),
            Workspace(name="Клуб №3 (Южный)",       city="Краснознаменск", address="ул. Южная, 5"),
            Workspace(name="Клуб №4 (Западный)",    city="Краснознаменск", address="пр. Западный, 33"),
            Workspace(name="Клуб №5 (Восточный)",   city="Краснознаменск", address="ул. Восточная, 7"),
        ]
        for c in clubs:
            db.add(c)
        db.flush()

        # ── Users — hash passwords explicitly here
        users = [
            User(workspace_id=clubs[0].id, fio="Иванов Алексей Петрович",
                 email="admin@fitnesson.ru",   hashed_pass=hash_password("admin123"),   role="admin"),
            User(workspace_id=clubs[0].id, fio="Петрова Мария Сергеевна",
                 email="manager@fitnesson.ru", hashed_pass=hash_password("manager123"), role="manager"),
            User(workspace_id=clubs[1].id, fio="Сидоров Игорь Васильевич",
                 email="cashier@fitnesson.ru", hashed_pass=hash_password("cashier123"), role="cashier"),
        ]
        for u in users:
            db.add(u)
        db.flush()

        # ── Services
        services = [
            Service(name="Абонемент Годовой",        price=36000, months=12, sub_type="annual"),
            Service(name="Абонемент Полугодовой",     price=20000, months=6,  sub_type="semi"),
            Service(name="Абонемент Месячный",        price=4500,  months=1,  sub_type="monthly"),
            Service(name="Персональная тренировка",   price=2000,  months=0,  sub_type="pt"),
            Service(name="Групповое занятие",         price=600,   months=0,  sub_type="group"),
            Service(name="SPA-процедура",             price=1800,  months=0,  sub_type="spa"),
        ]
        for s in services:
            db.add(s)
        db.flush()

        # ── Products
        raw_products = [
            ("Протеин Whey Gold",      "Питание",    2890, 23),
            ("Перчатки для зала",      "Аксессуары",  890, 12),
            ("Шейкер 700мл",           "Аксессуары",  450,  5),
            ("Аминокислоты BCAA",      "Питание",    1590, 31),
            ("Коврик для йоги",        "Аксессуары", 1200,  8),
            ("Гейнер Serious Mass",    "Питание",    3200, 15),
            ("Скакалка скоростная",    "Аксессуары",  680, 20),
            ("Предтреник C4 Original", "Питание",    1990, 10),
            ("Бандаж кистевой",        "Аксессуары",  350, 18),
        ]
        prods = []
        for name, cat, price, stock in raw_products:
            p = Product(workspace_id=clubs[0].id, name=name, category=cat, price=price, stock=stock)
            db.add(p)
            prods.append(p)
        db.flush()

        # ── Clients
        raw_clients = [
            ("Смирнова Анна Петровна",        "+7(916)123-45-67", "smirnova@mail.ru",    date(1990,  5, 12), clubs[0].id),
            ("Козлов Дмитрий Иванович",       "+7(905)234-56-78", "kozlov@gmail.com",    date(1985, 11, 20), clubs[0].id),
            ("Новикова Елена Сергеевна",       "+7(926)345-67-89", "novikova@yandex.ru",  date(1995,  3,  8), clubs[1].id),
            ("Морозов Сергей Алексеевич",      "+7(917)456-78-90", "morozov@mail.ru",     date(1978,  7, 15), clubs[1].id),
            ("Волкова Ирина Викторовна",       "+7(903)567-89-01", "volkova@gmail.com",   date(1992,  9, 25), clubs[2].id),
            ("Лебедев Константин Юрьевич",    "+7(929)678-90-12", "lebedev@mail.ru",     date(1988,  1, 30), clubs[0].id),
            ("Орлова Наталья Викторовна",     "+7(915)789-01-23", "orlova@yandex.ru",    date(1993,  6, 14), clubs[0].id),
            ("Зайцев Павел Андреевич",         "+7(906)890-12-34", "zaitsev@gmail.com",   date(1980,  3,  5), clubs[2].id),
            ("Соколова Ольга Михайловна",     "+7(916)901-23-45", "sokolova@mail.ru",    date(1997,  8, 22), clubs[1].id),
            ("Белов Артём Игоревич",           "+7(926)012-34-56", "belov@yandex.ru",     date(1991, 12, 10), clubs[3].id),
        ]
        clients_list = []
        for fio, phone, email, birth, wid in raw_clients:
            c = Client(workspace_id=wid, fio=fio, phone=phone, email=email, birth_date=birth)
            db.add(c)
            clients_list.append(c)
        db.flush()

        # ── Subscriptions
        sub_configs = [
            (clients_list[0], services[0], date(2025,  9, 1), date(2026, 8, 31), "active",  0),
            (clients_list[1], services[1], date(2025, 12, 1), date(2026, 5, 31), "active",  7),
            (clients_list[2], services[2], date(2026,  4, 1), date(2026, 4, 30), "expired", 0),
            (clients_list[3], services[0], date(2026,  1,15), date(2027, 1, 14), "active",  0),
            (clients_list[4], services[0], date(2025,  6, 1), date(2026, 5, 31), "frozen", 14),
            (clients_list[5], services[1], date(2026,  2, 1), date(2026, 7, 31), "active",  0),
            (clients_list[6], services[2], date(2026,  5, 1), date(2026, 5, 31), "active",  0),
            (clients_list[7], services[0], date(2025,  3,10), date(2026, 3,  9), "expired", 0),
        ]
        for cl, svc, start, end, status, frozen in sub_configs:
            db.add(Subscription(
                client_id=cl.id, service_id=svc.id,
                start_date=start, end_date=end,
                status=status, frozen_days=frozen
            ))

        # ── Demo sales
        random.seed(42)
        sale_templates = [
            (services[0], None,    "Абонемент Годовой",        36000),
            (services[1], None,    "Абонемент Полугодовой",    20000),
            (services[2], None,    "Абонемент Месячный",        4500),
            (None,        prods[0],"Протеин Whey Gold",         2890),
            (services[3], None,    "Персональная тренировка",   2000),
            (None,        prods[3],"Аминокислоты BCAA",         1590),
            (services[4], None,    "Групповое занятие",          600),
            (None,        prods[1],"Перчатки для зала",          890),
        ]
        cashier = users[0]
        for i in range(45):
            d = date(2026, 5, random.randint(1, 29))
            cl = random.choice(clients_list)
            tmpl = random.choice(sale_templates)
            disc = 0.1 if random.random() > 0.8 else 0
            amount = round(tmpl[3] * (1 - disc), 2)
            sale = Sale(
                workspace_id=random.choice(clubs[:3]).id,
                client_id=cl.id,
                cashier_id=cashier.id,
                total_amount=amount,
                discount_pct=disc * 100,
                promo_code="FIT10" if disc > 0 else None,
                status="completed",
            )
            db.add(sale)
            db.flush()
            db.add(SaleItem(
                sale_id=sale.id,
                product_id=tmpl[1].id if tmpl[1] else None,
                service_id=tmpl[0].id if tmpl[0] else None,
                name=tmpl[2], price=tmpl[3], qty=1,
            ))

        # ── Stock operations
        for p in prods[:4]:
            db.add(StockOperation(
                product_id=p.id, op_type="in",
                qty=random.randint(10, 50),
                price=round(p.price * 0.7, 2),
                note="Начальный приход"
            ))

        db.commit()
        print("✅ Database seeded successfully")

    except Exception as e:
        db.rollback()
        print(f"❌ Seed error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
