# ФитнессОн — АИС учёта товаров и услуг

**ВКР: Проектирование и разработка АИС по учёту товаров и услуг на примере ООО «ФитнессОн»**
Студент: Сергутов Даниил Евгеньевич, группа ОИСП-122
Специальность: 09.02.07 Информационные системы и программирование

---

## Технологический стек

| Компонент      | Технология                        |
|----------------|-----------------------------------|
| Backend        | Python 3.11 + FastAPI             |
| Frontend       | Vue.js 3 + Vite                   |
| СУБД           | SQLite (совместим с PostgreSQL 15)|
| Аутентификация | JWT + bcrypt                      |
| Контейнеризация| Docker + Docker Compose           |

---

## Быстрый запуск

### Способ 1 — Docker (рекомендуется, ничего не нужно устанавливать)

```bash
# 1. Установите Docker Desktop: https://www.docker.com/products/docker-desktop/
# 2. Откройте терминал в папке проекта
cd fitnesson
docker-compose up --build
```

Откройте браузер: **http://localhost:5173**

---

### Способ 2 — Локально без Docker

#### Бэкенд (Python)

```bash
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Бэкенд запустится на http://localhost:8000
Swagger документация: http://localhost:8000/docs

#### Фронтенд (Node.js)

```bash
# В новом терминале
cd frontend
npm install
npm run dev
```

Фронтенд запустится на http://localhost:5173

---

## Тестовые аккаунты

| Email                    | Пароль      | Роль              | Доступ                                    |
|--------------------------|-------------|-------------------|-------------------------------------------|
| admin@fitnesson.ru       | admin123    | Администратор     | Все разделы                               |
| manager@fitnesson.ru     | manager123  | Управляющий клуба | Клиенты, Продажи, Склад, Отчёты           |
| cashier@fitnesson.ru     | cashier123  | Кассир            | Клиенты, Продажи                          |

---

## Структура проекта

```
fitnesson/
├── backend/
│   ├── app/
│   │   ├── main.py          # Точка входа FastAPI
│   │   ├── database.py      # Подключение к БД (SQLAlchemy)
│   │   ├── seed.py          # Тестовые данные
│   │   ├── models/
│   │   │   └── models.py    # ORM-модели (9 сущностей)
│   │   ├── schemas/
│   │   │   └── schemas.py   # Pydantic-схемы (валидация)
│   │   ├── services/
│   │   │   └── auth.py      # JWT-аутентификация, bcrypt
│   │   └── routers/
│   │       ├── auth.py      # POST /api/auth/login
│   │       ├── clients.py   # CRUD клиентов, заморозка абонементов
│   │       ├── sales.py     # Продажи, промокоды, отмена
│   │       ├── stock.py     # Склад, приход товара
│   │       └── reports.py   # Дашборд, отчёты, ABC-анализ
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── main.js
│   │   ├── App.vue          # Главный компонент (навигация, layout)
│   │   ├── api.js           # Axios-клиент с interceptors
│   │   ├── router/index.js  # Vue Router (защищённые маршруты)
│   │   ├── stores/auth.js   # Pinia-хранилище авторизации
│   │   └── views/
│   │       ├── LoginView.vue
│   │       ├── DashboardView.vue   # KPI, графики, последние продажи
│   │       ├── ClientsView.vue     # Список клиентов с поиском
│   │       ├── ClientDetailView.vue # Карточка + заморозка абонемента
│   │       ├── NewClientView.vue   # Форма создания клиента
│   │       ├── SalesView.vue       # Продажи + форма новой продажи
│   │       ├── StockView.vue       # Склад + приход товара
│   │       ├── ReportsView.vue     # Отчёты + ABC-анализ
│   │       └── SettingsView.vue    # Профиль + системная информация
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
├── docker-compose.yml
└── README.md
```

---

## API Endpoints

| Метод  | URL                                           | Описание                        |
|--------|-----------------------------------------------|---------------------------------|
| POST   | /api/auth/login                               | Авторизация, получение JWT      |
| GET    | /api/clients                                  | Список клиентов (с поиском)     |
| POST   | /api/clients                                  | Создание клиента                |
| GET    | /api/clients/{id}                             | Карточка клиента                |
| PATCH  | /api/clients/{id}                             | Обновление клиента              |
| DELETE | /api/clients/{id}                             | Мягкое удаление                 |
| POST   | /api/clients/{id}/subscriptions/{sid}/freeze  | Заморозка абонемента            |
| POST   | /api/clients/{id}/subscriptions/{sid}/unfreeze| Разморозка абонемента           |
| GET    | /api/sales                                    | Список продаж                   |
| POST   | /api/sales                                    | Оформление продажи (ОФД, 1С)   |
| POST   | /api/sales/{id}/cancel                        | Отмена продажи                  |
| GET    | /api/sales/services                           | Справочник услуг                |
| GET    | /api/stock/products                           | Остатки на складе               |
| POST   | /api/stock/in                                 | Приход товара                   |
| GET    | /api/reports/dashboard                        | KPI дашборда                    |
| GET    | /api/reports/sales-by-club                    | Выручка по клубам               |
| GET    | /api/reports/abc                              | ABC-анализ ассортимента         |

Полная интерактивная документация: **http://localhost:8000/docs**

---

## Промокоды для тестирования

| Промокод | Скидка |
|----------|--------|
| FIT10    | 10%    |
| FIT20    | 20%    |
| NEW15    | 15%    |
