# Weather Data Pipeline System - Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Database Schema](#database-schema)
4. [API Integration](#api-integration)
5. [ETL Workflow](#etl-workflow)
6. [Configuration](#configuration)
7. [Troubleshooting](#troubleshooting)
8. [API Reference](#api-reference)

## System Overview

The Weather Data Pipeline System is a comprehensive data engineering solution that:
- Extracts real-time weather data from OpenWeatherMap API
- Transforms and validates the data
- Loads it into SQLite database
- Provides automated reporting and alerts
- Monitors system health and performance

### Key Features
- **Multi-city tracking**: Monitor weather for 5+ cities simultaneously
- **Automated scheduling**: Run data collection at configurable intervals
- **Data validation**: Comprehensive quality checks for all incoming data
- **Alert system**: Automated alerts for extreme weather conditions
- **Reporting**: Generate summary, statistics, and alert reports
- **Health monitoring**: Track system performance and data freshness
- **Error handling**: Robust error handling with retry mechanisms

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────┐
│                   Application Layer                     │
│              (WeatherPipelineApp)                       │
└─────────────┬───────────────────────────────────────────┘
              │
    ┌─────────┼─────────┬──────────┬──────────┐
    │         │         │          │          │
    ▼         ▼         ▼          ▼          ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
│ETLPipe │ │Schedul │ │Reprter │ │Monitor │ │Validtr │
└────────┘ └────────┘ └────────┘ └────────┘ └────────┘
    │         │         │          │          │
    └─────────┼─────────┴──────────┴──────────┘
              │
              ▼
    ┌─────────────────────────────┐
    │    API Client               │
    │ (OpenWeatherMap API)        │
    └─────────────────────────────┘
              │
    ┌─────────┴──────────┐
    │                    │
    ▼                    ▼
┌─────────────┐   ┌──────────────┐
│  Database   │   │  Log Files   │
│  (SQLite)   │   │              │
└─────────────┘   └──────────────┘
```

### Module Description

| Module | Purpose |
|--------|---------|
| `database.py` | SQLite database operations and queries |
| `api_client.py` | OpenWeatherMap API integration |
| `validators.py` | Data validation and quality checks |
| `etl_pipeline.py` | Extract, Transform, Load workflow |
| `scheduler.py` | Scheduled task execution |
| `reporter.py` | Report generation and formatting |
| `monitor.py` | System health and performance monitoring |
| `__main__.py` | Main application entry point |

## Database Schema

### Cities Table
```sql
CREATE TABLE cities (
    city_id INTEGER PRIMARY KEY AUTOINCREMENT,
    city_name TEXT NOT NULL UNIQUE,
    country TEXT,
    latitude REAL,
    longitude REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### Weather Data Table
```sql
CREATE TABLE weather_data (
    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
    city_id INTEGER NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    temperature_c REAL,
    humidity INTEGER,
    pressure_hpa REAL,
    wind_speed_mps REAL,
    weather_condition TEXT,
    FOREIGN KEY (city_id) REFERENCES cities (city_id)
)
```

### Alerts Table
```sql
CREATE TABLE alerts (
    alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
    city_id INTEGER NOT NULL,
    alert_type TEXT,
    alert_message TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (city_id) REFERENCES cities (city_id)
)
```

### Pipeline Log Table
```sql
CREATE TABLE pipeline_log (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT,
    records_processed INTEGER,
    errors_count INTEGER,
    execution_time_seconds REAL,
    details TEXT
)
```

### Entity Relationship Diagram
```
┌───────────────────┐
│      CITIES       │
├───────────────────┤
│ city_id (PK)      │
│ city_name         │
│ country           │
│ latitude          │
│ longitude         │
│ created_at        │
└───────────────────┘
        │
        │ (1:N)
        ├─────────────────┐
        │                 │
        ▼                 ▼
┌──────────────────┐  ┌──────────────────┐
│  WEATHER_DATA    │  │     ALERTS       │
├──────────────────┤  ├──────────────────┤
│ record_id (PK)   │  │ alert_id (PK)    │
│ city_id (FK)     │  │ city_id (FK)     │
│ timestamp        │  │ alert_type       │
│ temperature_c    │  │ alert_message    │
│ humidity         │  │ timestamp        │
│ pressure_hpa     │  │ resolved         │
│ wind_speed_mps   │  │                  │
│ weather_condition│  │                  │
└──────────────────┘  └──────────────────┘
```

## API Integration

### OpenWeatherMap API
- **Endpoint**: `http://api.openweathermap.org/data/2.5/weather`
- **Authentication**: API key required
- **Units**: Metric (Celsius)
- **Timeout**: 10 seconds
- **Retry attempts**: 3 with exponential backoff

### API Response Mapping
```python
{
    'city': 'Mumbai',
    'timestamp': datetime.now(),
    'latitude': 19.0760,
    'longitude': 72.8777,
    'temperature': 28.5,
    'feels_like': 27.0,
    'temp_min': 26.0,
    'temp_max': 31.0,
    'pressure': 1013,
    'humidity': 65,
    'wind_speed': 5.2,
    'cloudiness': 20,
    'weather_condition': 'Clear',
    'weather_description': 'clear sky',
    'visibility': 10000,
    'rain': 0,
    'sunrise': datetime(2021, 1, 1, 6, 0, 0),
    'sunset': datetime(2021, 1, 1, 18, 0, 0)
}
```

## ETL Workflow

### Extract Phase
- Fetches weather data from OpenWeatherMap API
- Handles API errors and retries
- Extracts data for all configured cities

### Transform Phase
- Validates data against defined ranges
- Checks data completeness and freshness
- Detects outliers
- Formats data for database insertion

### Load Phase
- Stores validated data in SQLite database
- Maintains referential integrity
- Logs errors for failed records

### Alert Checking
- Monitors temperature thresholds
- Monitors humidity levels
- Monitors pressure variations
- Creates alert records for extreme conditions

## Configuration

### Environment Variables
```bash
# API Configuration
OPENWEATHER_API_KEY=your_api_key_here

# Database Configuration
DATABASE_PATH=weather_data.db
DATABASE_BACKUP_PATH=backups/

# Logging
LOG_LEVEL=INFO

# Scheduler
SCHEDULER_INTERVAL=60
```

### Alert Thresholds
- Temperature high alert: > 30°C
- Humidity high alert: > 75%
- Pressure low alert: < 1000 hPa
- Pressure high alert: > 1030 hPa

### Validation Ranges
- Temperature: -50°C to 60°C
- Humidity: 0% to 100%
- Pressure: 870 hPa to 1085 hPa

## Troubleshooting

### API Connection Issues
**Problem**: "API connection failed"
**Solution**:
1. Check API key in config/.env
2. Verify internet connectivity
3. Check OpenWeatherMap API status

### Database Errors
**Problem**: "Database locked"
**Solution**:
1. Check if another instance is running
2. Delete .db-journal file
3. Restart the application

### Missing Data
**Problem**: "Data not being collected"
**Solution**:
1. Verify scheduler is enabled
2. Check log files for errors
3. Ensure database connectivity

### High Memory Usage
**Problem**: "Application consuming too much memory"
**Solution**:
1. Reduce scheduled collection frequency
2. Archive old data
3. Check for data leaks in logs

## API Reference

### Database Manager
```python
db = DatabaseManager()

# Insert city
db.insert_city('Mumbai', 'IN', 19.0760, 72.8777)

# Insert weather data
db.insert_weather_data('Mumbai', 28.5, 65, 1013, 5.2, 'Clear')

# Get latest weather
latest = db.get_latest_weather('Mumbai')

# Get statistics
stats = db.get_weather_statistics('Mumbai', days=7)

# Get alerts
alerts = db.get_recent_alerts(limit=10)
```

### ETL Pipeline
```python
pipeline = ETLPipeline()

# Run complete pipeline
report = pipeline.run()

# Get report
print(report['success_rate'])
```

### Scheduler
```python
scheduler = PipelineScheduler(interval_minutes=60)

# Start scheduler
scheduler.start()

# Run once
scheduler.run_once()

# Get history
history = scheduler.get_execution_history()

# Stop scheduler
scheduler.stop()
```

### Reporter
```python
reporter = ReportGenerator()

# Generate reports
summary = reporter.generate_summary_report()
stats = reporter.generate_statistics_report(days=7)
alerts = reporter.generate_alerts_report()

# Format and save
text = reporter.format_report_as_text(summary)
reporter.save_report_to_file(summary)
```

### Health Monitor
```python
monitor = HealthMonitor()

# Check health
health = monitor.check_system_health()

# Get metrics
metrics = monitor.get_performance_metrics()

# Format report
report = monitor.format_health_report_as_text()
```

## Performance Considerations

1. **Database Indexing**: Cities and weather data are indexed by city_id and timestamp
2. **Connection Pooling**: Database uses context managers for efficient connection handling
3. **API Rate Limiting**: Respects OpenWeatherMap API rate limits
4. **Error Recovery**: Implements retry mechanisms with exponential backoff
5. **Logging**: Comprehensive logging without excessive I/O

## Deployment Notes

1. Ensure Python 3.8+ is installed
2. Set up virtual environment
3. Install dependencies from requirements.txt
4. Configure API key in .env file
5. Run installation script
6. Start application using run script
