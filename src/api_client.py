"""
API client for Weather Data Pipeline System
"""
import requests
import logging
import hashlib
from datetime import datetime
from config.config import (
    API_KEY, API_BASE_URL, API_TIMEOUT, 
    API_RETRY_ATTEMPTS, API_RETRY_DELAY, LOG_FORMAT, API_KEY_PLACEHOLDER,
    DEMO_MODE, DEMO_MODE_ENABLED
)
import time

logging.basicConfig(format=LOG_FORMAT)
logger = logging.getLogger(__name__)


class WeatherAPIClient:
    """Client for OpenWeatherMap API"""
    
    def __init__(self, api_key=API_KEY):
        self.api_key = api_key
        self.base_url = API_BASE_URL
        self.timeout = API_TIMEOUT
        self.retry_attempts = API_RETRY_ATTEMPTS
        self.retry_delay = API_RETRY_DELAY
    
    def _has_valid_api_key(self):
        return bool(self.api_key and self.api_key != API_KEY_PLACEHOLDER)

    def _demo_weather_payload(self, city_name, country_code=None):
        """Generate deterministic offline weather data for demo mode."""
        city_key = f"{city_name},{country_code or ''}".lower()
        digest = hashlib.sha256(city_key.encode('utf-8')).digest()

        base_lat = 10 + (digest[0] / 255) * 40
        base_lon = 60 + (digest[1] / 255) * 50
        temperature = round(18 + (digest[2] / 255) * 18, 1)
        humidity = 35 + (digest[3] % 55)
        pressure = 990 + (digest[4] % 35)
        wind_speed = round(1 + (digest[5] / 255) * 8, 1)
        cloudiness = digest[6] % 100
        condition_map = ['Clear', 'Clouds', 'Rain', 'Mist', 'Drizzle']
        condition = condition_map[digest[7] % len(condition_map)]
        description_map = {
            'Clear': 'clear sky',
            'Clouds': 'scattered clouds',
            'Rain': 'light rain',
            'Mist': 'mist',
            'Drizzle': 'drizzle'
        }

        sunrise = datetime.now().replace(hour=6, minute=0, second=0, microsecond=0)
        sunset = datetime.now().replace(hour=18, minute=0, second=0, microsecond=0)

        return {
            'city': city_name,
            'timestamp': datetime.now(),
            'latitude': round(base_lat, 4),
            'longitude': round(base_lon, 4),
            'temperature': temperature,
            'feels_like': round(temperature - 1.2, 1),
            'temp_min': round(temperature - 2.0, 1),
            'temp_max': round(temperature + 2.5, 1),
            'pressure': pressure,
            'humidity': humidity,
            'wind_speed': wind_speed,
            'wind_direction': int((digest[8] / 255) * 360),
            'cloudiness': cloudiness,
            'weather_condition': condition,
            'weather_description': description_map[condition],
            'visibility': 8000 + (digest[9] % 2000),
            'rain': round((digest[10] / 255) * 2, 1),
            'sunrise': sunrise,
            'sunset': sunset,
            'demo_mode': True
        }
    
    def fetch_weather_data(self, city_name, country_code=None):
        """
        Fetch weather data for a city
        
        Args:
            city_name (str): Name of the city
            country_code (str): Optional country code
            
        Returns:
            dict: Weather data or None if error
        """
        if DEMO_MODE and DEMO_MODE_ENABLED and not self._has_valid_api_key():
            logger.warning(f"Using demo weather data for {city_name}; add a real OPENWEATHER_API_KEY to fetch live data.")
            return self._demo_weather_payload(city_name, country_code)

        if not self._has_valid_api_key():
            logger.error("OPENWEATHER_API_KEY is not configured. Create config/.env from config/.env.example and add a valid API key.")
            return None

        query = f"{city_name},{country_code}" if country_code else city_name
        params = {
            'q': query,
            'appid': self.api_key,
            'units': 'metric'
        }
        
        for attempt in range(self.retry_attempts):
            try:
                response = requests.get(
                    self.base_url, 
                    params=params, 
                    timeout=self.timeout
                )
                response.raise_for_status()
                
                data = response.json()
                logger.info(f"Successfully fetched weather data for {city_name}")
                
                return self._parse_weather_data(data, city_name)
                
            except requests.exceptions.Timeout:
                logger.warning(f"Timeout fetching data for {city_name}, attempt {attempt + 1}/{self.retry_attempts}")
                if attempt < self.retry_attempts - 1:
                    time.sleep(self.retry_delay)
            except requests.exceptions.ConnectionError as e:
                logger.warning(f"Connection error for {city_name}, attempt {attempt + 1}/{self.retry_attempts}: {e}")
                if attempt < self.retry_attempts - 1:
                    time.sleep(self.retry_delay)
            except requests.exceptions.HTTPError as e:
                if response.status_code == 401:
                    logger.error(f"Invalid API key: {e}")
                    if DEMO_MODE_ENABLED:
                        logger.warning(f"Falling back to demo weather data for {city_name}.")
                        return self._demo_weather_payload(city_name, country_code)
                    return None
                elif response.status_code == 404:
                    logger.warning(f"City '{city_name}' not found: {e}")
                    return None
                else:
                    logger.warning(f"HTTP error for {city_name}, attempt {attempt + 1}/{self.retry_attempts}: {e}")
                    if attempt < self.retry_attempts - 1:
                        time.sleep(self.retry_delay)
            except ValueError as e:
                logger.error(f"JSON decode error for {city_name}: {e}")
                return None
            except Exception as e:
                logger.error(f"Unexpected error fetching weather for {city_name}: {e}")
                return None
        
        logger.error(f"Failed to fetch weather data for {city_name} after {self.retry_attempts} attempts")
        if DEMO_MODE_ENABLED:
            logger.warning(f"Falling back to demo weather data for {city_name} after request failures.")
            return self._demo_weather_payload(city_name, country_code)
        return None
    
    def _parse_weather_data(self, data, city_name):
        """Parse API response and extract relevant fields"""
        try:
            return {
                'city': city_name,
                'timestamp': datetime.now(),
                'latitude': data['coord']['lat'],
                'longitude': data['coord']['lon'],
                'temperature': data['main']['temp'],
                'feels_like': data['main']['feels_like'],
                'temp_min': data['main']['temp_min'],
                'temp_max': data['main']['temp_max'],
                'pressure': data['main']['pressure'],
                'humidity': data['main']['humidity'],
                'wind_speed': data['wind']['speed'],
                'wind_direction': data['wind'].get('deg'),
                'cloudiness': data['clouds']['all'],
                'weather_condition': data['weather'][0]['main'],
                'weather_description': data['weather'][0]['description'],
                'visibility': data.get('visibility'),
                'rain': data.get('rain', {}).get('1h', 0),
                'sunrise': datetime.fromtimestamp(data['sys']['sunrise']),
                'sunset': datetime.fromtimestamp(data['sys']['sunset'])
            }
        except (KeyError, IndexError, TypeError) as e:
            logger.error(f"Error parsing weather data for {city_name}: {e}")
            return None
    
    def test_connection(self):
        """Test API connection"""
        if DEMO_MODE and DEMO_MODE_ENABLED and not self._has_valid_api_key():
            logger.info("Demo mode enabled; skipping live API connectivity check.")
            return True

        if not self._has_valid_api_key():
            logger.error("OPENWEATHER_API_KEY is not configured. Create config/.env from config/.env.example and add a valid API key.")
            return False

        try:
            response = requests.get(
                self.base_url,
                params={'q': 'London', 'appid': self.api_key, 'units': 'metric'},
                timeout=self.timeout
            )
            response.raise_for_status()
            logger.info("API connection test successful")
            return True
        except Exception as e:
            logger.error(f"API connection test failed: {e}")
            return False
