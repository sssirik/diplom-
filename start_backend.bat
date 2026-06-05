@echo off
echo Запуск бэкенда ФитнессОн...
cd /d "%~dp0backend"
if not exist venv (
  echo Создание виртуального окружения...
  python -m venv venv
)
call venv\Scripts\activate
echo Установка зависимостей...
pip install -r requirements.txt -q
echo Бэкенд: http://localhost:8000
echo Swagger: http://localhost:8000/docs
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
