"""
Reporting module for Weather Data Pipeline System
"""
import logging
from datetime import datetime, timedelta
from src.database import DatabaseManager
from config.config import REPORT_OUTPUT_DIR, LOG_FORMAT

logging.basicConfig(format=LOG_FORMAT)
logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates reports from weather data"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.output_dir = REPORT_OUTPUT_DIR
    
    def generate_summary_report(self):
        """Generate a summary report of current weather"""
        try:
            logger.info("Generating summary report")
            
            cities = self.db_manager.get_all_cities()
            db_stats = self.db_manager.get_database_statistics()
            
            report = {
                'timestamp': datetime.now().isoformat(),
                'report_type': 'SUMMARY',
                'database_statistics': db_stats,
                'cities_data': []
            }
            
            for city in cities:
                weather = self.db_manager.get_latest_weather(city['city_name'])
                if weather:
                    report['cities_data'].append({
                        'city_name': city['city_name'],
                        'country': city['country'],
                        'temperature': weather['temperature_c'],
                        'humidity': weather['humidity'],
                        'pressure': weather['pressure_hpa'],
                        'wind_speed': weather['wind_speed_mps'],
                        'condition': weather['weather_condition'],
                        'timestamp': weather['timestamp']
                    })
            
            logger.info(f"Summary report generated with {len(report['cities_data'])} cities")
            return report
            
        except Exception as e:
            logger.error(f"Error generating summary report: {e}")
            return None
    
    def generate_statistics_report(self, days=7):
        """Generate statistics report for past N days"""
        try:
            logger.info(f"Generating statistics report for {days} days")
            
            cities = self.db_manager.get_all_cities()
            report = {
                'timestamp': datetime.now().isoformat(),
                'report_type': 'STATISTICS',
                'period_days': days,
                'cities_statistics': []
            }
            
            for city in cities:
                stats = self.db_manager.get_weather_statistics(city['city_name'], days)
                if stats:
                    report['cities_statistics'].append({
                        'city_name': city['city_name'],
                        'country': city['country'],
                        'avg_temperature': round(stats['avg_temp'] or 0, 2),
                        'max_temperature': round(stats['max_temp'] or 0, 2),
                        'min_temperature': round(stats['min_temp'] or 0, 2),
                        'avg_humidity': round(stats['avg_humidity'] or 0, 2),
                        'avg_pressure': round(stats['avg_pressure'] or 0, 2),
                        'records_count': stats['record_count']
                    })
            
            logger.info(f"Statistics report generated for {len(report['cities_statistics'])} cities")
            return report
            
        except Exception as e:
            logger.error(f"Error generating statistics report: {e}")
            return None
    
    def generate_alerts_report(self):
        """Generate report of current alerts"""
        try:
            logger.info("Generating alerts report")
            
            alerts = self.db_manager.get_recent_alerts()
            report = {
                'timestamp': datetime.now().isoformat(),
                'report_type': 'ALERTS',
                'total_active_alerts': len(alerts) if alerts else 0,
                'alerts': []
            }
            
            if alerts:
                for alert in alerts:
                    report['alerts'].append({
                        'city_name': alert['city_name'],
                        'alert_type': alert['alert_type'],
                        'message': alert['alert_message'],
                        'timestamp': alert['timestamp'],
                        'resolved': alert['resolved']
                    })
            
            logger.info(f"Alerts report generated with {report['total_active_alerts']} active alerts")
            return report
            
        except Exception as e:
            logger.error(f"Error generating alerts report: {e}")
            return None
    
    def format_report_as_text(self, report):
        """Format report as readable text"""
        if not report:
            return "No report data available"
        
        report_type = report.get('report_type', 'UNKNOWN')
        timestamp = report.get('timestamp', 'Unknown')
        
        text = f"\n{'='*70}\n"
        text += f"{'WEATHER DATA PIPELINE REPORT':^70}\n"
        text += f"Type: {report_type}\n"
        text += f"Generated: {timestamp}\n"
        text += f"{'='*70}\n\n"
        
        if report_type == 'SUMMARY':
            text += self._format_summary_text(report)
        elif report_type == 'STATISTICS':
            text += self._format_statistics_text(report)
        elif report_type == 'ALERTS':
            text += self._format_alerts_text(report)
        
        return text
    
    def _format_summary_text(self, report):
        """Format summary report as text"""
        text = "DATABASE STATISTICS:\n"
        text += f"  Cities tracked: {report['database_statistics']['cities_tracked']}\n"
        text += f"  Total records: {report['database_statistics']['total_records']}\n"
        text += f"  Data start date: {report['database_statistics']['data_start_date']}\n\n"
        
        text += "CURRENT WEATHER SNAPSHOT:\n"
        text += "-" * 70 + "\n"
        
        for city_data in report.get('cities_data', []):
            text += f"📍 {city_data['city_name']}: {city_data['temperature']}°C, "
            text += f"{city_data['humidity']}% humidity, {city_data['condition']}\n"
        
        return text
    
    def _format_statistics_text(self, report):
        """Format statistics report as text"""
        text = f"WEATHER STATISTICS (Last {report['period_days']} days):\n"
        text += "-" * 70 + "\n"
        
        for city_stats in report.get('cities_statistics', []):
            text += f"\n{city_stats['city_name']} ({city_stats['country']}):\n"
            text += f"  Temperature: {city_stats['min_temperature']}°C to {city_stats['max_temperature']}°C "
            text += f"(avg: {city_stats['avg_temperature']}°C)\n"
            text += f"  Humidity: {city_stats['avg_humidity']}% (avg)\n"
            text += f"  Pressure: {city_stats['avg_pressure']} hPa (avg)\n"
            text += f"  Records: {city_stats['records_count']}\n"
        
        return text
    
    def _format_alerts_text(self, report):
        """Format alerts report as text"""
        total = report['total_active_alerts']
        text = f"TOTAL ACTIVE ALERTS: {total}\n"
        text += "-" * 70 + "\n"
        
        if total > 0:
            for alert in report.get('alerts', []):
                text += f"\n⚠️  {alert['city_name']}: {alert['alert_type']}\n"
                text += f"   Message: {alert['message']}\n"
                text += f"   Time: {alert['timestamp']}\n"
        else:
            text += "No active alerts\n"
        
        return text
    
    def save_report_to_file(self, report, filename=None):
        """Save report to file"""
        try:
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                report_type = report.get('report_type', 'report').lower()
                filename = f"{report_type}_{timestamp}.txt"
            
            filepath = f"{self.output_dir}{filename}"
            with open(filepath, 'w') as f:
                f.write(self.format_report_as_text(report))
            
            logger.info(f"Report saved to {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error saving report: {e}")
            return None
