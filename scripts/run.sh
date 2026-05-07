#!/bin/bash
# Run script for Weather Data Pipeline System

# Activate virtual environment
if [[ "$OS" == "Windows_NT" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Run the application
python -m src.__main__
