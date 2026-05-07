"""
Database module for Weather Data Pipeline System
"""
import sqlite3
import logging
from datetime import datetime
from contextlib import contextmanager
from config.config import DATABASE_PATH, LOG_FORMAT

logging.basicConfig(format=LOG_FORMAT)
logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages SQLite database operations"""
    
    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = db_path
        self._connection = None
        self.init_database()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        if self.db_path == ':memory:':
            if self._connection is None:
                self._connection = sqlite3.connect(self.db_path)
                self._connection.row_factory = sqlite3.Row
            conn = self._connection
        else:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            if self.db_path != ':memory:':
                conn.close()
    
    def init_database(self):
        """Initialize database with tables"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Create cities table
                cursor.execute('''CREATE TABLE IF NOT EXISTS cities (
                    city_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    city_name TEXT NOT NULL UNIQUE,
                    country TEXT,
                    latitude REAL,
                    longitude REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )''')
                
                # Create weather_data table
                cursor.execute('''CREATE TABLE IF NOT EXISTS weather_data (
                    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    city_id INTEGER NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    temperature_c REAL,
                    humidity INTEGER,
                    pressure_hpa REAL,
                    wind_speed_mps REAL,
                    weather_condition TEXT,
                    FOREIGN KEY (city_id) REFERENCES cities (city_id)
                )''')
                
                # Create alerts table
                cursor.execute('''CREATE TABLE IF NOT EXISTS alerts (
                    alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    city_id INTEGER NOT NULL,
                    alert_type TEXT,
                    alert_message TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    resolved BOOLEAN DEFAULT FALSE,
                    FOREIGN KEY (city_id) REFERENCES cities (city_id)
                )''')
                
                # Create pipeline_log table
                cursor.execute('''CREATE TABLE IF NOT EXISTS pipeline_log (
                    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT,
                    records_processed INTEGER,
                    errors_count INTEGER,
                    execution_time_seconds REAL,
                    details TEXT
                )''')
                
                logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    def insert_city(self, city_name, country, latitude, longitude):
        """Insert or update a city"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''INSERT OR IGNORE INTO cities 
                    (city_name, country, latitude, longitude) 
                    VALUES (?, ?, ?, ?)''',
                    (city_name, country, latitude, longitude))
                logger.info(f"City '{city_name}' inserted/updated")
        except Exception as e:
            logger.error(f"Error inserting city: {e}")
            raise
    
    def insert_weather_data(self, city_name, temperature, humidity, pressure, wind_speed, condition):
        """Insert weather data for a city"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Get city_id
                cursor.execute('SELECT city_id FROM cities WHERE city_name = ?', (city_name,))
                result = cursor.fetchone()
                
                if result:
                    city_id = result[0]
                    cursor.execute('''INSERT INTO weather_data 
                        (city_id, temperature_c, humidity, pressure_hpa, wind_speed_mps, weather_condition)
                        VALUES (?, ?, ?, ?, ?, ?)''',
                        (city_id, temperature, humidity, pressure, wind_speed, condition))
                    logger.info(f"Weather data inserted for {city_name}")
                else:
                    logger.warning(f"City '{city_name}' not found in database")
        except Exception as e:
            logger.error(f"Error inserting weather data: {e}")
            raise
    
    def insert_alert(self, city_name, alert_type, message):
        """Insert an alert"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('SELECT city_id FROM cities WHERE city_name = ?', (city_name,))
                result = cursor.fetchone()
                
                if result:
                    city_id = result[0]
                    cursor.execute('''INSERT INTO alerts 
                        (city_id, alert_type, alert_message)
                        VALUES (?, ?, ?)''',
                        (city_id, alert_type, message))
                    logger.info(f"Alert inserted for {city_name}: {alert_type}")
        except Exception as e:
            logger.error(f"Error inserting alert: {e}")
            raise
    
    def get_latest_weather(self, city_name):
        """Get latest weather data for a city"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT wd.* FROM weather_data wd
                    JOIN cities c ON wd.city_id = c.city_id
                    WHERE c.city_name = ?
                    ORDER BY wd.timestamp DESC
                    LIMIT 1
                ''', (city_name,))
                return cursor.fetchone()
        except Exception as e:
            logger.error(f"Error retrieving weather data: {e}")
            raise
    
    def get_all_cities(self):
        """Get all cities"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM cities')
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error retrieving cities: {e}")
            raise
    
    def get_weather_statistics(self, city_name, days=7):
        """Get weather statistics for a city"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT 
                        AVG(temperature_c) as avg_temp,
                        MAX(temperature_c) as max_temp,
                        MIN(temperature_c) as min_temp,
                        AVG(humidity) as avg_humidity,
                        AVG(pressure_hpa) as avg_pressure,
                        COUNT(*) as record_count
                    FROM weather_data wd
                    JOIN cities c ON wd.city_id = c.city_id
                    WHERE c.city_name = ? AND wd.timestamp > datetime('now', '-' || ? || ' days')
                ''', (city_name, days))
                return cursor.fetchone()
        except Exception as e:
            logger.error(f"Error retrieving statistics: {e}")
            raise
    
    def log_pipeline_run(self, status, records_processed, errors_count, execution_time, details=''):
        """Log pipeline execution"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''INSERT INTO pipeline_log 
                    (status, records_processed, errors_count, execution_time_seconds, details)
                    VALUES (?, ?, ?, ?, ?)''',
                    (status, records_processed, errors_count, execution_time, details))
                logger.info(f"Pipeline run logged: {status}")
        except Exception as e:
            logger.error(f"Error logging pipeline run: {e}")
            raise
    
    def get_recent_alerts(self, limit=10):
        """Get recent alerts"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT a.*, c.city_name FROM alerts a
                    JOIN cities c ON a.city_id = c.city_id
                    WHERE a.resolved = FALSE
                    ORDER BY a.timestamp DESC
                    LIMIT ?
                ''', (limit,))
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error retrieving alerts: {e}")
            raise
    
    def get_database_statistics(self):
        """Get database statistics"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('SELECT COUNT(*) FROM cities')
                cities_count = cursor.fetchone()[0]
                
                cursor.execute('SELECT COUNT(*) FROM weather_data')
                records_count = cursor.fetchone()[0]
                
                cursor.execute('SELECT DATE(MIN(timestamp)) FROM weather_data')
                data_start_date = cursor.fetchone()[0]
                
                return {
                    'cities_tracked': cities_count,
                    'total_records': records_count,
                    'data_start_date': data_start_date
                }
        except Exception as e:
            logger.error(f"Error retrieving database statistics: {e}")
            return {}
