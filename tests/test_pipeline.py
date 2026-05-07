"""
Unit tests for Weather Data Pipeline System
"""
import unittest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from src.validators import DataValidator, QualityChecker
from src.database import DatabaseManager


class TestDataValidator(unittest.TestCase):
    """Test data validation"""
    
    def setUp(self):
        self.validator = DataValidator()
    
    def test_valid_weather_data(self):
        """Test validation of valid data"""
        data = {
            'city': 'Mumbai',
            'temperature': 28.5,
            'humidity': 65,
            'pressure': 1013,
            'wind_speed': 5.2,
            'timestamp': datetime.now()
        }
        is_valid, errors = self.validator.validate_weather_data(data)
        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)
    
    def test_invalid_temperature(self):
        """Test validation of invalid temperature"""
        data = {
            'city': 'Mumbai',
            'temperature': 75,  # Out of range
            'humidity': 65,
            'pressure': 1013,
            'wind_speed': 5.2
        }
        is_valid, errors = self.validator.validate_weather_data(data)
        self.assertFalse(is_valid)
        self.assertTrue(any('Temperature' in error for error in errors))
    
    def test_invalid_humidity(self):
        """Test validation of invalid humidity"""
        data = {
            'city': 'Mumbai',
            'temperature': 28.5,
            'humidity': 150,  # Out of range
            'pressure': 1013,
            'wind_speed': 5.2
        }
        is_valid, errors = self.validator.validate_weather_data(data)
        self.assertFalse(is_valid)
        self.assertTrue(any('Humidity' in error for error in errors))
    
    def test_missing_city(self):
        """Test validation of missing city"""
        data = {
            'temperature': 28.5,
            'humidity': 65,
            'pressure': 1013,
            'wind_speed': 5.2
        }
        is_valid, errors = self.validator.validate_weather_data(data)
        self.assertFalse(is_valid)
        self.assertTrue(any('City' in error for error in errors))


class TestQualityChecker(unittest.TestCase):
    """Test data quality checks"""
    
    def setUp(self):
        self.checker = QualityChecker()
    
    def test_data_completeness(self):
        """Test data completeness check"""
        complete_data = {
            'city': 'Mumbai',
            'temperature': 28.5,
            'humidity': 65,
            'pressure': 1013,
            'wind_speed': 5.2
        }
        result = self.checker.check_data_completeness(complete_data)
        self.assertTrue(result)
    
    def test_incomplete_data(self):
        """Test incomplete data"""
        incomplete_data = {
            'city': 'Mumbai',
            'temperature': 28.5
        }
        result = self.checker.check_data_completeness(incomplete_data)
        self.assertFalse(result)
    
    def test_data_freshness(self):
        """Test data freshness check"""
        fresh_timestamp = datetime.now()
        result = self.checker.check_data_freshness(fresh_timestamp)
        self.assertTrue(result)
    
    def test_outlier_detection(self):
        """Test outlier detection"""
        normal_data = {
            'temperature': 28.5,
            'humidity': 65,
            'pressure': 1013
        }
        result = self.checker.check_outliers(normal_data)
        self.assertTrue(result)
        
        outlier_data = {
            'temperature': 80,  # Outlier
            'humidity': 65,
            'pressure': 1013
        }
        result = self.checker.check_outliers(outlier_data)
        self.assertFalse(result)


class TestDatabaseManager(unittest.TestCase):
    """Test database operations"""
    
    def setUp(self):
        self.db = DatabaseManager(':memory:')  # Use in-memory database for tests
    
    def test_insert_city(self):
        """Test city insertion"""
        self.db.insert_city('TestCity', 'TC', 0.0, 0.0)
        cities = self.db.get_all_cities()
        self.assertGreater(len(cities), 0)
    
    def test_database_statistics(self):
        """Test database statistics"""
        self.db.insert_city('TestCity', 'TC', 0.0, 0.0)
        stats = self.db.get_database_statistics()
        self.assertIn('cities_tracked', stats)
        self.assertGreater(stats['cities_tracked'], 0)


class TestAPIMocking(unittest.TestCase):
    """Test API client with mocking"""
    
    @patch('src.api_client.requests.get')
    def test_fetch_weather_data(self, mock_get):
        """Test weather data fetching with mocked API"""
        from src.api_client import WeatherAPIClient
        
        # Mock API response
        mock_response = Mock()
        mock_response.json.return_value = {
            'coord': {'lat': 19.0760, 'lon': 72.8777},
            'main': {
                'temp': 28.5,
                'feels_like': 27.0,
                'temp_min': 26.0,
                'temp_max': 31.0,
                'pressure': 1013,
                'humidity': 65
            },
            'wind': {'speed': 5.2, 'deg': 180},
            'clouds': {'all': 20},
            'weather': [{'main': 'Clear', 'description': 'clear sky'}],
            'visibility': 10000,
            'sys': {'sunrise': 1609459200, 'sunset': 1609502400}
        }
        mock_get.return_value = mock_response
        
        client = WeatherAPIClient('test_key')
        result = client.fetch_weather_data('Mumbai')
        
        self.assertIsNotNone(result)
        self.assertEqual(result['city'], 'Mumbai')
        self.assertEqual(result['temperature'], 28.5)


class TestIntegration(unittest.TestCase):
    """Integration tests"""
    
    @patch('src.api_client.WeatherAPIClient.fetch_weather_data')
    def test_etl_pipeline(self, mock_fetch):
        """Test complete ETL pipeline"""
        from src.etl_pipeline import ETLPipeline
        
        # Mock API response
        mock_fetch.return_value = {
            'city': 'TestCity',
            'timestamp': datetime.now(),
            'temperature': 28.5,
            'humidity': 65,
            'pressure': 1013,
            'wind_speed': 5.2,
            'weather_condition': 'Clear',
            'latitude': 0.0,
            'longitude': 0.0
        }
        
        pipeline = ETLPipeline()
        pipeline.db_manager = DatabaseManager(':memory:')
        pipeline.initialize_cities()
        
        report = pipeline.run()
        
        self.assertIsNotNone(report)
        self.assertGreater(report['total_processed'], 0)


def run_tests():
    """Run all tests"""
    unittest.main(argv=[''], verbosity=2, exit=False)


if __name__ == '__main__':
    run_tests()
