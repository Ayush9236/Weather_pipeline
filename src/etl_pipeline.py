"""
ETL Pipeline module for Weather Data Pipeline System
"""
import logging
import time
from datetime import datetime
from src.database import DatabaseManager
from src.api_client import WeatherAPIClient
from src.validators import DataValidator, QualityChecker
from config.config import CITIES_TO_TRACK, LOG_FORMAT

logging.basicConfig(format=LOG_FORMAT)
logger = logging.getLogger(__name__)


class ETLPipeline:
    """Extract, Transform, Load pipeline"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.api_client = WeatherAPIClient()
        self.validator = DataValidator()
        self.quality_checker = QualityChecker()
        self.pipeline_stats = {
            'total_processed': 0,
            'successful': 0,
            'failed': 0,
            'errors': []
        }
    
    def initialize_cities(self):
        """Initialize cities in database"""
        try:
            for city in CITIES_TO_TRACK:
                self.db_manager.insert_city(
                    city['name'],
                    city['country'],
                    city['lat'],
                    city['lon']
                )
            logger.info(f"Initialized {len(CITIES_TO_TRACK)} cities")
        except Exception as e:
            logger.error(f"Error initializing cities: {e}")
            self.pipeline_stats['errors'].append(f"City initialization error: {e}")
    
    def extract(self):
        """Extract phase: Fetch data from API"""
        logger.info("Starting EXTRACT phase")
        extracted_data = []
        
        for city in CITIES_TO_TRACK:
            try:
                weather_data = self.api_client.fetch_weather_data(city['name'], city['country'])
                if weather_data:
                    extracted_data.append(weather_data)
                    logger.info(f"Successfully extracted data for {city['name']}")
                else:
                    self.pipeline_stats['failed'] += 1
                    error_msg = f"Failed to extract data for {city['name']}"
                    logger.warning(error_msg)
                    self.pipeline_stats['errors'].append(error_msg)
            except Exception as e:
                self.pipeline_stats['failed'] += 1
                error_msg = f"Error extracting data for {city['name']}: {e}"
                logger.error(error_msg)
                self.pipeline_stats['errors'].append(error_msg)
        
        logger.info(f"EXTRACT phase complete: {len(extracted_data)} records extracted")
        return extracted_data
    
    def transform(self, raw_data):
        """Transform phase: Clean and validate data"""
        logger.info("Starting TRANSFORM phase")
        transformed_data = []
        
        for data in raw_data:
            city_name = data.get('city', 'Unknown')
            
            try:
                # Validate data
                is_valid, errors = self.validator.validate_weather_data(data)
                
                if not is_valid:
                    logger.warning(f"Validation failed for {city_name}: {errors}")
                    self.pipeline_stats['failed'] += 1
                    self.pipeline_stats['errors'].extend(errors)
                    continue
                
                # Check data quality
                self.quality_checker.check_data_completeness(data)
                self.quality_checker.check_data_freshness(data['timestamp'])
                self.quality_checker.check_outliers(data)
                
                # Transform data to database format
                transformed_record = {
                    'city_name': data['city'],
                    'temperature': data['temperature'],
                    'humidity': data['humidity'],
                    'pressure': data['pressure'],
                    'wind_speed': data['wind_speed'],
                    'condition': data['weather_condition'],
                    'raw_data': data
                }
                
                transformed_data.append(transformed_record)
                logger.info(f"Data transformed successfully for {city_name}")
                
            except Exception as e:
                self.pipeline_stats['failed'] += 1
                error_msg = f"Transform error for {city_name}: {e}"
                logger.error(error_msg)
                self.pipeline_stats['errors'].append(error_msg)
        
        logger.info(f"TRANSFORM phase complete: {len(transformed_data)} records transformed")
        return transformed_data
    
    def load(self, transformed_data):
        """Load phase: Store data in database"""
        logger.info("Starting LOAD phase")
        
        for record in transformed_data:
            try:
                self.db_manager.insert_weather_data(
                    record['city_name'],
                    record['temperature'],
                    record['humidity'],
                    record['pressure'],
                    record['wind_speed'],
                    record['condition']
                )
                self.pipeline_stats['successful'] += 1
                logger.info(f"Data loaded for {record['city_name']}")
                
            except Exception as e:
                self.pipeline_stats['failed'] += 1
                error_msg = f"Load error for {record['city_name']}: {e}"
                logger.error(error_msg)
                self.pipeline_stats['errors'].append(error_msg)
        
        logger.info(f"LOAD phase complete: {self.pipeline_stats['successful']} records loaded")
    
    def check_alerts(self, transformed_data):
        """Check for alert conditions"""
        from config.config import (
            TEMPERATURE_ALERT_THRESHOLD,
            HUMIDITY_ALERT_THRESHOLD,
            PRESSURE_ALERT_THRESHOLD_LOW,
            PRESSURE_ALERT_THRESHOLD_HIGH
        )
        
        logger.info("Checking for alert conditions")
        alerts_triggered = 0
        
        for record in transformed_data:
            city_name = record['city_name']
            
            # Temperature alert
            if record['temperature'] > TEMPERATURE_ALERT_THRESHOLD:
                alert_msg = f"High temperature: {record['temperature']}°C"
                self.db_manager.insert_alert(city_name, 'TEMPERATURE_HIGH', alert_msg)
                alerts_triggered += 1
                logger.warning(f"Alert for {city_name}: {alert_msg}")
            
            # Humidity alert
            if record['humidity'] > HUMIDITY_ALERT_THRESHOLD:
                alert_msg = f"High humidity: {record['humidity']}%"
                self.db_manager.insert_alert(city_name, 'HUMIDITY_HIGH', alert_msg)
                alerts_triggered += 1
                logger.warning(f"Alert for {city_name}: {alert_msg}")
            
            # Pressure alerts
            if record['pressure'] < PRESSURE_ALERT_THRESHOLD_LOW:
                alert_msg = f"Low pressure: {record['pressure']}hPa"
                self.db_manager.insert_alert(city_name, 'PRESSURE_LOW', alert_msg)
                alerts_triggered += 1
                logger.warning(f"Alert for {city_name}: {alert_msg}")
            
            if record['pressure'] > PRESSURE_ALERT_THRESHOLD_HIGH:
                alert_msg = f"High pressure: {record['pressure']}hPa"
                self.db_manager.insert_alert(city_name, 'PRESSURE_HIGH', alert_msg)
                alerts_triggered += 1
                logger.warning(f"Alert for {city_name}: {alert_msg}")
        
        logger.info(f"Alert check complete: {alerts_triggered} alerts triggered")
        return alerts_triggered
    
    def run(self):
        """Run the complete ETL pipeline"""
        logger.info("Starting ETL Pipeline execution")
        start_time = time.time()
        
        try:
            # Extract phase
            raw_data = self.extract()
            self.pipeline_stats['total_processed'] = len(raw_data)
            
            # Transform phase
            transformed_data = self.transform(raw_data)
            
            # Load phase
            self.load(transformed_data)
            
            # Check alerts
            self.check_alerts(transformed_data)
            
            # Calculate execution time
            execution_time = time.time() - start_time
            self.pipeline_stats['execution_time'] = execution_time
            
            # Log pipeline run
            status = 'SUCCESS' if self.pipeline_stats['failed'] == 0 else 'PARTIAL_SUCCESS'
            self.db_manager.log_pipeline_run(
                status,
                self.pipeline_stats['successful'],
                self.pipeline_stats['failed'],
                execution_time,
                f"Processed: {self.pipeline_stats['total_processed']}, Successful: {self.pipeline_stats['successful']}, Failed: {self.pipeline_stats['failed']}"
            )
            
            logger.info(f"ETL Pipeline execution complete. Status: {status}, Time: {execution_time:.2f}s")
            return self.get_pipeline_report()
            
        except Exception as e:
            logger.error(f"Critical error in ETL pipeline: {e}")
            self.pipeline_stats['errors'].append(f"Pipeline execution error: {e}")
            return self.get_pipeline_report()
    
    def get_pipeline_report(self):
        """Get pipeline execution report"""
        return {
            'timestamp': datetime.now().isoformat(),
            'total_processed': self.pipeline_stats['total_processed'],
            'successful': self.pipeline_stats['successful'],
            'failed': self.pipeline_stats['failed'],
            'success_rate': (self.pipeline_stats['successful'] / max(self.pipeline_stats['total_processed'], 1)) * 100,
            'execution_time': self.pipeline_stats.get('execution_time', 0),
            'errors': self.pipeline_stats['errors']
        }
