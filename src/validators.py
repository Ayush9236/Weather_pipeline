"""
Data validation module for Weather Data Pipeline System
"""
import logging
from config.config import (
    MIN_TEMPERATURE, MAX_TEMPERATURE,
    MIN_HUMIDITY, MAX_HUMIDITY,
    MIN_PRESSURE, MAX_PRESSURE, LOG_FORMAT
)

logging.basicConfig(format=LOG_FORMAT)
logger = logging.getLogger(__name__)


class DataValidator:
    """Validates weather data"""
    
    def __init__(self):
        self.min_temp = MIN_TEMPERATURE
        self.max_temp = MAX_TEMPERATURE
        self.min_humidity = MIN_HUMIDITY
        self.max_humidity = MAX_HUMIDITY
        self.min_pressure = MIN_PRESSURE
        self.max_pressure = MAX_PRESSURE
        self.validation_errors = []
    
    def validate_weather_data(self, data):
        """
        Validate weather data
        
        Args:
            data (dict): Weather data to validate
            
        Returns:
            tuple: (is_valid, errors_list)
        """
        self.validation_errors = []
        
        if not data or not isinstance(data, dict):
            self.validation_errors.append("Data is empty or invalid type")
            return False, self.validation_errors
        
        # Validate city name
        if not data.get('city'):
            self.validation_errors.append("City name is missing")
        
        # Validate temperature
        if data.get('temperature') is not None:
            if not isinstance(data['temperature'], (int, float)):
                self.validation_errors.append("Temperature must be numeric")
            elif not (self.min_temp <= data['temperature'] <= self.max_temp):
                self.validation_errors.append(
                    f"Temperature {data['temperature']}°C out of valid range "
                    f"({self.min_temp}°C to {self.max_temp}°C)"
                )
        
        # Validate humidity
        if data.get('humidity') is not None:
            if not isinstance(data['humidity'], (int, float)):
                self.validation_errors.append("Humidity must be numeric")
            elif not (self.min_humidity <= data['humidity'] <= self.max_humidity):
                self.validation_errors.append(
                    f"Humidity {data['humidity']}% out of valid range "
                    f"({self.min_humidity}% to {self.max_humidity}%)"
                )
        
        # Validate pressure
        if data.get('pressure') is not None:
            if not isinstance(data['pressure'], (int, float)):
                self.validation_errors.append("Pressure must be numeric")
            elif not (self.min_pressure <= data['pressure'] <= self.max_pressure):
                self.validation_errors.append(
                    f"Pressure {data['pressure']}hPa out of valid range "
                    f"({self.min_pressure}hPa to {self.max_pressure}hPa)"
                )
        
        # Validate wind speed
        if data.get('wind_speed') is not None:
            if not isinstance(data['wind_speed'], (int, float)):
                self.validation_errors.append("Wind speed must be numeric")
            elif data['wind_speed'] < 0:
                self.validation_errors.append("Wind speed cannot be negative")
        
        # Validate latitude and longitude
        if data.get('latitude') is not None:
            if not isinstance(data['latitude'], (int, float)):
                self.validation_errors.append("Latitude must be numeric")
            elif not (-90 <= data['latitude'] <= 90):
                self.validation_errors.append("Latitude must be between -90 and 90")
        
        if data.get('longitude') is not None:
            if not isinstance(data['longitude'], (int, float)):
                self.validation_errors.append("Longitude must be numeric")
            elif not (-180 <= data['longitude'] <= 180):
                self.validation_errors.append("Longitude must be between -180 and 180")
        
        if self.validation_errors:
            logger.warning(f"Validation errors for {data.get('city', 'Unknown')}: {self.validation_errors}")
            return False, self.validation_errors
        
        logger.info(f"Data validation successful for {data.get('city', 'Unknown')}")
        return True, []
    
    def get_validation_report(self):
        """Get current validation errors"""
        return {
            'errors_count': len(self.validation_errors),
            'errors': self.validation_errors
        }


class QualityChecker:
    """Checks data quality"""
    
    def __init__(self):
        self.quality_metrics = {}
    
    def check_data_completeness(self, data):
        """Check if all required fields are present"""
        required_fields = [
            'city', 'temperature', 'humidity', 'pressure', 'wind_speed'
        ]
        missing = [field for field in required_fields if field not in data or data[field] is None]
        
        completeness_score = ((len(required_fields) - len(missing)) / len(required_fields)) * 100
        self.quality_metrics['completeness'] = {
            'score': completeness_score,
            'missing_fields': missing
        }
        
        return completeness_score >= 80
    
    def check_data_freshness(self, timestamp):
        """Check if data is recent (within last hour)"""
        from datetime import datetime, timedelta
        
        now = datetime.now()
        if isinstance(timestamp, str):
            try:
                timestamp = datetime.fromisoformat(timestamp)
            except:
                return False
        
        age = now - timestamp
        is_fresh = age < timedelta(hours=1)
        self.quality_metrics['freshness'] = {
            'is_fresh': is_fresh,
            'age_minutes': age.total_seconds() / 60
        }
        
        return is_fresh
    
    def check_outliers(self, data, historical_data=None):
        """Check for outlier values"""
        outliers = []
        
        # Check temperature against expected range
        if data.get('temperature'):
            if data['temperature'] > 55 or data['temperature'] < -40:
                outliers.append(('temperature', data['temperature']))
        
        # Check humidity against valid range
        if data.get('humidity') and (data['humidity'] > 100 or data['humidity'] < 0):
            outliers.append(('humidity', data['humidity']))
        
        self.quality_metrics['outliers'] = {
            'found': len(outliers) > 0,
            'outlier_fields': outliers
        }
        
        return len(outliers) == 0
    
    def get_quality_report(self):
        """Get data quality report"""
        return self.quality_metrics
