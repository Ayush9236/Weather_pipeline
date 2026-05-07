@echo off
REM Installation script for Weather Data Pipeline System (Windows)

echo Weather Data Pipeline System - Installation Script
echo ==================================================

REM Check Python installation
echo Checking Python installation...
python --version

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Create necessary directories
echo Creating directories...
if not exist logs mkdir logs
if not exist reports mkdir reports
if not exist backups mkdir backups
if not exist database mkdir database

REM Configure environment
echo Setting up configuration...
copy config\.env.example config\.env
echo WARNING: Please update config\.env with your OpenWeatherMap API key

REM Initialize database
echo Initializing database...
python -c "from src.database import DatabaseManager; db = DatabaseManager(); print('Database initialized successfully')"

echo.
echo Installation complete!
echo ==================================================
echo Next steps:
echo 1. Update config\.env with your OpenWeatherMap API key
echo    Get key from: https://openweathermap.org/api
echo 2. Run: python -m src.__main__
echo.
