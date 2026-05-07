# Weather Data Pipeline System - API Reference

## Table of Contents
1. [Database Manager API](#database-manager-api)
2. [API Client](#api-client)
3. [ETL Pipeline](#etl-pipeline)
4. [Validators](#validators)
5. [Scheduler](#scheduler)
6. [Reporter](#reporter)
7. [Monitor](#monitor)
8. [Main Application](#main-application)

---

## Database Manager API

### Class: `DatabaseManager`

Manages all database operations for the weather pipeline system.

#### Constructor
```python
from src.database import DatabaseManager

db = DatabaseManager(db_path='weather_data.db')
```

#### Context Manager
```python
# Use context manager for safe database transactions
with db.get_connection() as conn:
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM cities')
```

#### Methods

##### `init_database()`
Initialize database with tables.

```python
db.init_database()
```

##### `insert_city(city_name, country, latitude, longitude)`
Insert or update a city.

**Parameters:**
- `city_name` (str): Name of the city
- `country` (str): Country code
- `latitude` (float): City latitude
- `longitude` (float): City longitude

**Example:**
```python
db.insert_city('Mumbai', 'IN', 19.0760, 72.8777)
```

##### `insert_weather_data(city_name, temperature, humidity, pressure, wind_speed, condition)`
Insert weather data for a city.

**Parameters:**
- `city_name` (str): Name of the city
- `temperature` (float): Temperature in Celsius
- `humidity` (int): Humidity percentage (0-100)
- `pressure` (float): Pressure in hPa
- `wind_speed` (float): Wind speed in m/s
- `condition` (str): Weather condition description

**Example:**
```python
db.insert_weather_data('Mumbai', 28.5, 65, 1013, 5.2, 'Clear')
```

##### `insert_alert(city_name, alert_type, message)`
Insert an alert for a city.

**Parameters:**
- `city_name` (str): Name of the city
- `alert_type` (str): Type of alert (e.g., 'TEMPERATURE_HIGH', 'HUMIDITY_HIGH')
- `message` (str): Alert message

**Example:**
```python
db.insert_alert('Mumbai', 'TEMPERATURE_HIGH', 'Temperature exceeded 30°C')
```

##### `get_latest_weather(city_name)` → Row
Get latest weather data for a city.

**Parameters:**
- `city_name` (str): Name of the city

**Returns:** Database row object with weather data

**Example:**
```python
weather = db.get_latest_weather('Mumbai')
print(f"Temperature: {weather['temperature_c']}°C")
print(f"Humidity: {weather['humidity']}%")
print(f"Condition: {weather['weather_condition']}")
```

##### `get_all_cities()` → List[Row]
Get all tracked cities.

**Returns:** List of city records

**Example:**
```python
cities = db.get_all_cities()
for city in cities:
    print(f"{city['city_name']}, {city['country']} - Lat: {city['latitude']}, Lon: {city['longitude']}")
```

##### `get_weather_statistics(city_name, days=7)` → Row
Get weather statistics for a city.

**Parameters:**
- `city_name` (str): Name of the city
- `days` (int): Number of days to analyze

**Returns:** Statistics record with min, max, average values

**Example:**
```python
stats = db.get_weather_statistics('Mumbai', days=7)
print(f"Average Temperature: {stats['avg_temp']}°C")
print(f"Max Temperature: {stats['max_temp']}°C")
print(f"Min Temperature: {stats['min_temp']}°C")
print(f"Average Humidity: {stats['avg_humidity']}%")
print(f"Records: {stats['record_count']}")
```

##### `log_pipeline_run(status, records_processed, errors_count, execution_time, details='')`
Log pipeline execution.

**Parameters:**
- `status` (str): Execution status ('SUCCESS', 'FAILED', 'PARTIAL_SUCCESS')
- `records_processed` (int): Number of records processed
- `errors_count` (int): Number of errors
- `execution_time` (float): Execution time in seconds
- `details` (str): Additional details

**Example:**
```python
db.log_pipeline_run('SUCCESS', 5, 0, 12.5, 'All cities processed successfully')
```

##### `get_recent_alerts(limit=10)` → List[Row]
Get recent unresolved alerts.

**Parameters:**
- `limit` (int): Maximum number of alerts to return

**Returns:** List of alert records

**Example:**
```python
alerts = db.get_recent_alerts(limit=10)
for alert in alerts:
    print(f"{alert['city_name']}: {alert['alert_type']} - {alert['alert_message']}")
```

##### `get_database_statistics()` → Dict
Get overall database statistics.

**Returns:** Dictionary with statistics

**Example:**
```python
stats = db.get_database_statistics()
print(f"Cities tracked: {stats['cities_tracked']}")
print(f"Total records: {stats['total_records']}")
print(f"Data start date: {stats['data_start_date']}")
```

---

## API Client

### Class: `WeatherAPIClient`

Manages interaction with OpenWeatherMap API.

#### Constructor
```python
from src.api_client import WeatherAPIClient

client = WeatherAPIClient(api_key='your_api_key_here')
```

#### Methods

##### `fetch_weather_data(city_name, country_code=None)` → Dict | None
Fetch weather data for a city.

**Parameters:**
- `city_name` (str): Name of the city
- `country_code` (str, optional): Country code (e.g., 'IN', 'US')

**Returns:** Weather data dictionary or None if error

**Example:**
```python
weather = client.fetch_weather_data('Mumbai', 'IN')
if weather:
    print(f"Temperature: {weather['temperature']}°C")
    print(f"Humidity: {weather['humidity']}%")
    print(f"Condition: {weather['weather_condition']}")
else:
    print("Failed to fetch weather data")
```

**Returned Data Structure:**
```python
{
    'city': 'Mumbai',
    'timestamp': datetime.datetime(...),
    'latitude': 19.0760,
    'longitude': 72.8777,
    'temperature': 28.5,
    'feels_like': 27.0,
    'temp_min': 26.0,
    'temp_max': 31.0,
    'pressure': 1013,
    'humidity': 65,
    'wind_speed': 5.2,
    'wind_direction': 180,
    'cloudiness': 20,
    'weather_condition': 'Clear',
    'weather_description': 'clear sky',
    'visibility': 10000,
    'rain': 0,
    'sunrise': datetime.datetime(...),
    'sunset': datetime.datetime(...)
}
```

##### `test_connection()` → Bool
Test API connection.

**Returns:** True if connection successful, False otherwise

**Example:**
```python
if client.test_connection():
    print("API connection successful!")
else:
    print("API connection failed!")
```

---

## ETL Pipeline

### Class: `ETLPipeline`

Main ETL pipeline orchestrator.

#### Constructor
```python
from src.etl_pipeline import ETLPipeline

pipeline = ETLPipeline()
```

#### Methods

##### `initialize_cities()`
Initialize all configured cities in database.

**Example:**
```python
pipeline.initialize_cities()
```

##### `extract()` → List[Dict]
Extract phase - fetch data from API.

**Returns:** List of raw weather data

**Example:**
```python
raw_data = pipeline.extract()
print(f"Extracted {len(raw_data)} records")
```

##### `transform(raw_data)` → List[Dict]
Transform phase - validate and clean data.

**Parameters:**
- `raw_data` (List[Dict]): Raw weather data

**Returns:** List of transformed data ready for loading

**Example:**
```python
transformed = pipeline.transform(raw_data)
```

##### `load(transformed_data)`
Load phase - insert data into database.

**Parameters:**
- `transformed_data` (List[Dict]): Transformed data

**Example:**
```python
pipeline.load(transformed)
```

##### `check_alerts(transformed_data)` → int
Check for alert conditions.

**Parameters:**
- `transformed_data` (List[Dict]): Transformed data

**Returns:** Number of alerts triggered

**Example:**
```python
alert_count = pipeline.check_alerts(transformed)
print(f"Alerts triggered: {alert_count}")
```

##### `run()` → Dict
Execute complete ETL pipeline.

**Returns:** Pipeline execution report

**Example:**
```python
report = pipeline.run()
print(f"Total processed: {report['total_processed']}")
print(f"Successful: {report['successful']}")
print(f"Failed: {report['failed']}")
print(f"Success rate: {report['success_rate']:.1f}%")
print(f"Execution time: {report['execution_time']:.2f}s")
```

##### `get_pipeline_report()` → Dict
Get pipeline execution report.

**Returns:** Detailed execution report

---

## Validators

### Class: `DataValidator`

Validates weather data against defined ranges and rules.

#### Constructor
```python
from src.validators import DataValidator

validator = DataValidator()
```

#### Methods

##### `validate_weather_data(data)` → Tuple[bool, List[str]]
Validate weather data.

**Parameters:**
- `data` (Dict): Weather data to validate

**Returns:** Tuple of (is_valid, error_messages)

**Example:**
```python
data = {
    'city': 'Mumbai',
    'temperature': 28.5,
    'humidity': 65,
    'pressure': 1013,
    'wind_speed': 5.2
}

is_valid, errors = validator.validate_weather_data(data)
if is_valid:
    print("Data is valid!")
else:
    print("Validation errors:")
    for error in errors:
        print(f"  - {error}")
```

##### `get_validation_report()` → Dict
Get validation report.

**Returns:** Validation report with error count and details

---

### Class: `QualityChecker`

Checks data quality and completeness.

#### Constructor
```python
from src.validators import QualityChecker

checker = QualityChecker()
```

#### Methods

##### `check_data_completeness(data)` → bool
Check if all required fields are present.

**Parameters:**
- `data` (Dict): Data to check

**Returns:** True if data is >= 80% complete

##### `check_data_freshness(timestamp)` → bool
Check if data is recent (within last hour).

**Parameters:**
- `timestamp` (datetime): Data timestamp

**Returns:** True if data is fresh

##### `check_outliers(data)` → bool
Check for outlier values.

**Parameters:**
- `data` (Dict): Data to check

**Returns:** True if no outliers detected

##### `get_quality_report()` → Dict
Get quality check report.

**Returns:** Quality metrics dictionary

---

## Scheduler

### Class: `PipelineScheduler`

Manages scheduled execution of ETL pipeline.

#### Constructor
```python
from src.scheduler import PipelineScheduler

scheduler = PipelineScheduler(interval_minutes=60)
```

#### Methods

##### `start(daemon=True)`
Start the scheduler in a separate thread.

**Parameters:**
- `daemon` (bool): Run as daemon thread

**Example:**
```python
scheduler.start(daemon=True)
```

##### `stop()`
Stop the scheduler.

**Example:**
```python
scheduler.stop()
```

##### `run_once()`
Run pipeline immediately.

**Example:**
```python
scheduler.run_once()
```

##### `run_scheduler()`
Run scheduler loop (internal use).

##### `execute_pipeline()`
Execute pipeline job (called by scheduler).

##### `get_execution_history(limit=10)` → List[Dict]
Get recent execution history.

**Parameters:**
- `limit` (int): Number of recent executions

**Returns:** List of execution records

**Example:**
```python
history = scheduler.get_execution_history(limit=5)
for execution in history:
    print(f"Execution: {execution['timestamp']}")
    print(f"Report: {execution['report']}")
```

##### `get_next_run_time()` → datetime
Get next scheduled run time.

**Returns:** Next run datetime

**Example:**
```python
next_run = scheduler.get_next_run_time()
print(f"Next run: {next_run}")
```

---

## Reporter

### Class: `ReportGenerator`

Generates various reports from collected data.

#### Constructor
```python
from src.reporter import ReportGenerator

reporter = ReportGenerator()
```

#### Methods

##### `generate_summary_report()` → Dict
Generate current weather summary report.

**Returns:** Summary report dictionary

**Example:**
```python
summary = reporter.generate_summary_report()
text = reporter.format_report_as_text(summary)
print(text)
```

##### `generate_statistics_report(days=7)` → Dict
Generate statistical analysis report.

**Parameters:**
- `days` (int): Number of days to analyze

**Returns:** Statistics report dictionary

**Example:**
```python
stats = reporter.generate_statistics_report(days=30)
```

##### `generate_alerts_report()` → Dict
Generate active alerts report.

**Returns:** Alerts report dictionary

**Example:**
```python
alerts = reporter.generate_alerts_report()
```

##### `format_report_as_text(report)` → str
Format report as readable text.

**Parameters:**
- `report` (Dict): Report dictionary

**Returns:** Formatted text string

**Example:**
```python
text = reporter.format_report_as_text(summary)
print(text)
```

##### `save_report_to_file(report, filename=None)` → str
Save report to file.

**Parameters:**
- `report` (Dict): Report dictionary
- `filename` (str, optional): Custom filename

**Returns:** Path to saved file

**Example:**
```python
filepath = reporter.save_report_to_file(summary, 'weather_summary.txt')
```

---

## Monitor

### Class: `HealthMonitor`

Monitors system health and performance.

#### Constructor
```python
from src.monitor import HealthMonitor

monitor = HealthMonitor()
```

#### Methods

##### `check_system_health()` → Dict
Check overall system health.

**Returns:** Health status dictionary

**Example:**
```python
health = monitor.check_system_health()
print(f"Overall Status: {health['overall_status']}")
```

##### `get_performance_metrics()` → Dict
Get performance metrics.

**Returns:** Metrics dictionary

**Example:**
```python
metrics = monitor.get_performance_metrics()
print(f"Database size: {metrics['database_size']['size_mb']} MB")
```

##### `format_health_report_as_text()` → str
Format health report as text.

**Returns:** Formatted text string

---

## Main Application

### Class: `WeatherPipelineApp`

Main application class orchestrating all components.

#### Constructor
```python
from src.__main__ import WeatherPipelineApp

app = WeatherPipelineApp()
```

#### Methods

##### `initialize()` → bool
Initialize the application.

**Returns:** True if initialization successful

**Example:**
```python
if app.initialize():
    print("App initialized successfully")
```

##### `start()` → bool
Start the application.

**Returns:** True if started successfully

**Example:**
```python
app.start()
```

##### `stop()`
Stop the application.

**Example:**
```python
app.stop()
```

##### `run_once()`
Run pipeline once.

**Example:**
```python
app.run_once()
```

##### `display_system_status()`
Display current system status.

**Example:**
```python
app.display_system_status()
```

---

## Complete Example Usage

```python
from src.__main__ import WeatherPipelineApp
from src.database import DatabaseManager
from src.reporter import ReportGenerator

# Initialize application
app = WeatherPipelineApp()

# Run once
app.run_once()

# Or start with scheduler
# app.start()

# Query data
db = DatabaseManager()
latest = db.get_latest_weather('Mumbai')
stats = db.get_weather_statistics('Mumbai', days=7)
alerts = db.get_recent_alerts()

# Generate reports
reporter = ReportGenerator()
summary = reporter.generate_summary_report()
summary_text = reporter.format_report_as_text(summary)
print(summary_text)

# Check system health
from src.monitor import HealthMonitor
monitor = HealthMonitor()
health = monitor.check_system_health()
print(f"System Status: {health['overall_status']}")
```

---

**For more information, see [DOCUMENTATION.md](DOCUMENTATION.md)**
