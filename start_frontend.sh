#!/bin/bash
echo "🚀 Запуск фронтенда ФитнессОн..."
cd "$(dirname "$0")/frontend"

if [ ! -d "node_modules" ]; then
  echo "📦 Установка npm-зависимостей..."
  npm install
fi

echo "✅ Фронтенд запускается на http://localhost:5173"
npm run dev
