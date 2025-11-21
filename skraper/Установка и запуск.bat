@echo off
title Internet Scanner v4.0 - Установка и запуск
color 0A
chcp 65001 >nul
cls

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║          INTERNET SCANNER v4.0 PRO — Автоустановка и запуск     ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

:: Проверка Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [✗] Python НЕ установлен!
    echo.
    echo     Скачай и установи Python с официального сайта:
    echo     https://www.python.org/downloads/
    echo.
    echo     █ ОБЯЗАТЕЛЬНО поставь галочку "Add Python to PATH" !!!
    echo.
    pause
    exit /b
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
echo [✓] Python найден: %PYTHON_VER%

echo.
echo [↻] Установка / обновление нужных библиотек...
echo.
pip install --upgrade pip --quiet
pip install aiohttp aiofiles beautifulsoup4 --quiet

if %errorlevel% neq 0 (
    echo.
    echo [✗] Ошибка при установке библиотек. Попробуй запустить от имени администратора.
    pause
    exit /b
)

echo.
echo [✓] Все библиотеки успешно установлены/обновлены!
echo.
echo [↻] Загрузка свежих прокси и запуск сканера...
echo.

python "Internet_Scanner_Final.py"

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                  Программа завершена                     ║
echo ╚══════════════════════════════════════════════════════════╝
echo.
pause