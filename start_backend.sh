#!/bin/bash
echo "🚀 Запуск бэкенда ФитнессОн..."
cd "$(dirname "$0")/backend"

if [ ! -d "venv" ]; then
  echo "📦 Создание виртуального окружения..."
  python3 -m venv venv
fi

source venv/bin/activate
echo "📦 Установка зависимостей..."
pip install -r requirements.txt -q

echo "✅ Бэкенд запускается на http://localhost:8000"
echo "📖 Swagger docs: http://localhost:8000/docs"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
