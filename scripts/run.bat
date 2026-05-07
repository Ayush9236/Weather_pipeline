@echo off
REM Run script for Weather Data Pipeline System (Windows)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run the application
python -m src.__main__
