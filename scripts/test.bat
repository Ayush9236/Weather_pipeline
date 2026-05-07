@echo off
REM Test script for Weather Data Pipeline System (Windows)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run tests
python -m pytest tests/ -v --cov=src/

echo Tests completed!
