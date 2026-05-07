"""
Configuration settings for Weather Data Pipeline System
"""
import os
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

CONFIG_DIR = Path(__file__).resolve().parent
load_dotenv(CONFIG_DIR / '.env')


def _normalize_env_value(value):
    if value is None:
        return ''
    return str(value).strip()

# API Configuration
API_KEY = _normalize_env_value(os.getenv('OPENWEATHER_API_KEY'))
API_KEY_PLACEHOLDER = 'your_api_key_here'
API_KEY_CONFIGURED = bool(API_KEY and API_KEY != API_KEY_PLACEHOLDER)
DEMO_MODE = not API_KEY_CONFIGURED
DEMO_MODE_ENABLED = os.getenv('WEATHER_PIPELINE_DEMO_MODE', '1').strip().lower() not in ('0', 'false', 'no')
API_BASE_URL = 'https://api.openweathermap.org/data/2.5/weather'
API_TIMEOUT = 10
API_RETRY_ATTEMPTS = 3
API_RETRY_DELAY = 5  # seconds

# Database Configuration
DATABASE_PATH = os.getenv('DATABASE_PATH', 'weather_data.db')
DATABASE_BACKUP_PATH = os.getenv('DATABASE_BACKUP_PATH', 'backups/')

# Cities to track
CITIES_TO_TRACK = [
    {'name': 'Mumbai', 'country': 'IN', 'lat': 19.0760, 'lon': 72.8777},
    {'name': 'Delhi', 'country': 'IN', 'lat': 28.7041, 'lon': 77.1025},
    {'name': 'Bangalore', 'country': 'IN', 'lat': 12.9716, 'lon': 77.5946},
    {'name': 'Chennai', 'country': 'IN', 'lat': 13.0827, 'lon': 80.2707},
    {'name': 'Kolkata', 'country': 'IN', 'lat': 22.5726, 'lon': 88.3639},
]

# Scheduler Configuration
SCHEDULER_INTERVAL = 60  # minutes
SCHEDULER_ENABLED = True

# Alert Configuration
TEMPERATURE_ALERT_THRESHOLD = 30  # degrees Celsius
HUMIDITY_ALERT_THRESHOLD = 75  # percentage
PRESSURE_ALERT_THRESHOLD_LOW = 1000  # hPa
PRESSURE_ALERT_THRESHOLD_HIGH = 1030  # hPa

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = 'logs/pipeline.log'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# Data Validation
MIN_TEMPERATURE = -50  # Celsius
MAX_TEMPERATURE = 60   # Celsius
MIN_HUMIDITY = 0       # Percentage
MAX_HUMIDITY = 100     # Percentage
MIN_PRESSURE = 870     # hPa
MAX_PRESSURE = 1085    # hPa

# Reporting Configuration
REPORT_GENERATION_INTERVAL = timedelta(hours=1)
REPORT_OUTPUT_DIR = 'reports/'
ENABLE_ALERTS = True
