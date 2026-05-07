#!/bin/bash
# Installation script for Weather Data Pipeline System

echo "Weather Data Pipeline System - Installation Script"
echo "=================================================="

# Check Python installation
echo "Checking Python installation..."
python --version

# Create virtual environment
echo "Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
if [[ "$OS" == "Windows_NT" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p logs/
mkdir -p reports/
mkdir -p backups/
mkdir -p database/

# Configure environment
echo "Setting up configuration..."
cp config/.env.example config/.env
echo "⚠️  Please update config/.env with your OpenWeatherMap API key"

# Initialize database
echo "Initializing database..."
python -c "from src.database import DatabaseManager; db = DatabaseManager(); print('Database initialized successfully')"

echo ""
echo "Installation complete!"
echo "=================================================="
echo "Next steps:"
echo "1. Update config/.env with your OpenWeatherMap API key"
echo "   Get key from: https://openweathermap.org/api"
echo "2. Run: python -m src.__main__"
echo ""
