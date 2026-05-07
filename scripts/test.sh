#!/bin/bash
# Test script for Weather Data Pipeline System

# Activate virtual environment
if [[ "$OS" == "Windows_NT" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Run tests
python -m pytest tests/ -v --cov=src/

echo "Tests completed!"
