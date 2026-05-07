# Weather Data Pipeline System - Setup Guide

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation Steps](#installation-steps)
3. [Configuration](#configuration)
4. [Verification](#verification)
5. [Troubleshooting](#troubleshooting)

## System Requirements

### Operating System
- Windows 10/11
- Linux (Ubuntu 18.04+)
- macOS 10.14+

### Software Requirements
- Python 3.8 or higher
- pip package manager
- Git (optional, for cloning repository)
- 500MB free disk space

### Network Requirements
- Internet connection for API calls
- Access to OpenWeatherMap API servers

## Installation Steps

### Step 1: Download/Clone Project

```bash
# Navigate to your desired directory
cd Desktop/DEV_3

# Clone if using git
git clone <repository-url> weather_pipeline

# Or extract the provided ZIP file
```

### Step 2: Verify Python Installation

```bash
# Check Python version (should be 3.8+)
python --version

# Verify pip is installed
pip --version
```

### Step 3: Run Installation Script

#### For Windows:
```bash
# Open Command Prompt or PowerShell
cd weather_pipeline
scripts\install.bat
```

#### For Linux/macOS:
```bash
# Open Terminal
cd weather_pipeline
chmod +x scripts/install.sh
bash scripts/install.sh
```

### Step 4: Configure API Key

#### Get OpenWeatherMap API Key:

1. Go to https://openweathermap.org
2. Click "Sign Up" and create an account
3. Log in to your account
4. Go to API keys page
5. Copy your default API key

#### Configure API Key:

```bash
# Edit the config file
# Windows: Edit config\.env
# Linux/macOS: Edit config/.env

# Add your API key:
OPENWEATHER_API_KEY=your_copied_api_key_here
```

### Step 5: Initialize Database

The database is automatically initialized on first run. To manually initialize:

```bash
# Windows
python -c "from src.database import DatabaseManager; db = DatabaseManager(); print('Database initialized')"

# Linux/macOS
python -c "from src.database import DatabaseManager; db = DatabaseManager(); print('Database initialized')"
```

## Configuration

### Environment File (config/.env)

```ini
# OpenWeatherMap API Configuration
OPENWEATHER_API_KEY=your_api_key_here

# Database Configuration
DATABASE_PATH=weather_data.db
DATABASE_BACKUP_PATH=backups/

# Logging
LOG_LEVEL=INFO

# Scheduler
SCHEDULER_INTERVAL=60
```

### Configuration File (config/config.py)

Edit to customize:

```python
# Cities to track
CITIES_TO_TRACK = [
    {'name': 'Mumbai', 'country': 'IN', 'lat': 19.0760, 'lon': 72.8777},
    {'name': 'Delhi', 'country': 'IN', 'lat': 28.7041, 'lon': 77.1025},
    # Add more cities here
]

# Refresh interval in minutes
SCHEDULER_INTERVAL = 60

# Alert thresholds
TEMPERATURE_ALERT_THRESHOLD = 30  # Celsius
HUMIDITY_ALERT_THRESHOLD = 75     # Percentage
```

## Verification

### Verify Installation

#### Windows:
```bash
# Check virtual environment is set up
cd weather_pipeline
venv\Scripts\activate.bat

# Verify packages installed
pip list

# Check database exists
dir database\
```

#### Linux/macOS:
```bash
# Check virtual environment
cd weather_pipeline
source venv/bin/activate

# Verify packages
pip list

# Check database directory
ls -la database/
```

### Test API Connection

```bash
# Activate virtual environment first
# Windows: venv\Scripts\activate.bat
# Linux/macOS: source venv/bin/activate

# Test connection
python -c "from src.api_client import WeatherAPIClient; client = WeatherAPIClient(); print('API Test:', client.test_connection())"
```

### Run First Data Collection

```bash
# Activate virtual environment if not already done
# Windows: venv\Scripts\activate.bat
# Linux/macOS: source venv/bin/activate

# Run pipeline once
python -c "from src.etl_pipeline import ETLPipeline; pipeline = ETLPipeline(); pipeline.initialize_cities(); report = pipeline.run(); print(report)"
```

## Running the Application

### Standard Execution

#### Windows:
```bash
scripts\run.bat
```

#### Linux/macOS:
```bash
bash scripts/run.sh
```

### Expected Output

```
WEATHER DATA PIPELINE SYSTEM - STARTED
====================================================================
System initialized and running!
Scheduler interval: 60 minutes

Press Ctrl+C to stop the application

====================================================================
```

### Manual Execution with Debugging

```bash
# Activate virtual environment
# Windows: venv\Scripts\activate.bat
# Linux/macOS: source venv/bin/activate

# Run with verbose output
python -m src.__main__

# Or run one-time collection
python -c "from src.__main__ import WeatherPipelineApp; app = WeatherPipelineApp(); app.run_once()"
```

## Checking Generated Files

### Database Files
```bash
# View database file
dir database\weather_data.db

# Query database
python -c "from src.database import DatabaseManager; db = DatabaseManager(); stats = db.get_database_statistics(); print(stats)"
```

### Log Files
```bash
# View recent logs (Windows)
type logs\pipeline.log

# View recent logs (Linux/macOS)
tail logs/pipeline.log
```

### Report Files
```bash
# List generated reports
dir reports\   # Windows
ls reports/    # Linux/macOS
```

## Troubleshooting

### Issue: "Python command not found"
**Solution:**
- Ensure Python is installed and added to system PATH
- Restart terminal/command prompt after installation
- Verify: `python --version`

### Issue: "No module named 'requests'"
**Solution:**
```bash
# Activate virtual environment
# Then reinstall packages
pip install -r requirements.txt
```

### Issue: "API key invalid"
**Solution:**
- Verify API key is copied correctly from OpenWeatherMap
- Check config/.env file syntax
- Ensure no extra spaces or quotes

### Issue: "Database locked error"
**Solution:**
- Close all other instances of the application
- Delete `weather_data.db-journal` file if exists
- Restart the application

### Issue: "Scheduler not running"
**Solution:**
- Check SCHEDULER_ENABLED is True in config.py
- Verify system time is correct
- Check logs for errors

### Issue: "No data being collected"
**Solution:**
- Check internet connection
- Verify API key validity
- Check logs for API errors
- Ensure cities are properly configured

## Advanced Configuration

### Custom Cities

Edit `config/config.py`:

```python
CITIES_TO_TRACK = [
    {'name': 'London', 'country': 'UK', 'lat': 51.5074, 'lon': -0.1278},
    {'name': 'Paris', 'country': 'FR', 'lat': 48.8566, 'lon': 2.3522},
    {'name': 'Tokyo', 'country': 'JP', 'lat': 35.6762, 'lon': 139.6503},
    # Add more cities
]
```

### Custom Alert Thresholds

```python
# In config/config.py
TEMPERATURE_ALERT_THRESHOLD = 35  # Higher threshold
HUMIDITY_ALERT_THRESHOLD = 80     # Higher threshold
PRESSURE_ALERT_THRESHOLD_LOW = 990
PRESSURE_ALERT_THRESHOLD_HIGH = 1040
```

### Custom Collection Interval

```python
# In config/config.py
SCHEDULER_INTERVAL = 30  # Collect every 30 minutes instead of 60
```

## Performance Tuning

### Reduce Memory Usage
- Increase scheduler interval
- Archive old data periodically

### Speed Up Collection
- Reduce number of cities
- Use faster internet connection

### Database Performance
- Run periodic maintenance
- Archive data older than 90 days

## Next Steps

1. ✅ Installation complete
2. ✅ Configuration done
3. ✅ First run successful?
   - Yes: Go to data analysis
   - No: Check troubleshooting section

## Data Analysis

Once data is collected, you can:

```python
# Query weather data
from src.database import DatabaseManager
db = DatabaseManager()

# Get latest weather
latest = db.get_latest_weather('Mumbai')

# Get statistics
stats = db.get_weather_statistics('Mumbai', days=7)

# Get all alerts
alerts = db.get_recent_alerts()
```

## Maintenance

### Regular Tasks
- Check log file size (archive if > 100MB)
- Verify database size
- Update cities list if needed
- Backup database periodically

### Backup Database

```bash
# Create backup
copy database\weather_data.db backups\weather_data_backup_$(date).db

# Or use backup script if available
bash scripts/backup.sh
```

---

**Installation Complete! You're ready to collect weather data! 🌤️**
