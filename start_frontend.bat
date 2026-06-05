@echo off
echo Запуск фронтенда ФитнессОн...
cd /d "%~dp0frontend"
if not exist node_modules (
  echo Установка npm-зависимостей...
  npm install
)
echo Фронтенд: http://localhost:5173
npm run dev
