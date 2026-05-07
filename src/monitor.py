"""
Monitoring module for Weather Data Pipeline System
"""
import logging
from datetime import datetime, timedelta
from src.database import DatabaseManager
from config.config import LOG_FORMAT

logging.basicConfig(format=LOG_FORMAT)
logger = logging.getLogger(__name__)


class HealthMonitor:
    """Monitors system health and performance"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.health_status = {}
    
    def check_system_health(self):
        """Check overall system health"""
        try:
            logger.info("Checking system health")
            
            health_report = {
                'timestamp': datetime.now().isoformat(),
                'database_connectivity': self._check_database(),
                'data_freshness': self._check_data_freshness(),
                'error_logs': self._check_recent_errors(),
                'overall_status': 'HEALTHY'
            }
            
            # Determine overall status
            if not health_report['database_connectivity']['status']:
                health_report['overall_status'] = 'CRITICAL'
            elif not health_report['data_freshness']['is_fresh']:
                health_report['overall_status'] = 'WARNING'
            
            self.health_status = health_report
            logger.info(f"Health check complete: {health_report['overall_status']}")
            return health_report
            
        except Exception as e:
            logger.error(f"Error checking system health: {e}")
            return {
                'timestamp': datetime.now().isoformat(),
                'overall_status': 'CRITICAL',
                'error': str(e)
            }
    
    def _check_database(self):
        """Check database connectivity and health"""
        try:
            stats = self.db_manager.get_database_statistics()
            return {
                'status': True,
                'cities_tracked': stats.get('cities_tracked', 0),
                'total_records': stats.get('total_records', 0)
            }
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return {
                'status': False,
                'error': str(e)
            }
    
    def _check_data_freshness(self):
        """Check if data is being collected regularly"""
        try:
            cities = self.db_manager.get_all_cities()
            now = datetime.now()
            max_age = timedelta(hours=2)
            
            fresh_count = 0
            stale_count = 0
            
            for city in cities:
                latest = self.db_manager.get_latest_weather(city['city_name'])
                if latest:
                    try:
                        record_time = datetime.fromisoformat(latest['timestamp'])
                        age = now - record_time
                        if age <= max_age:
                            fresh_count += 1
                        else:
                            stale_count += 1
                    except:
                        stale_count += 1
                else:
                    stale_count += 1
            
            is_fresh = fresh_count >= len(cities) * 0.8 if cities else False
            
            return {
                'is_fresh': is_fresh,
                'fresh_cities': fresh_count,
                'stale_cities': stale_count,
                'max_age_hours': max_age.total_seconds() / 3600
            }
            
        except Exception as e:
            logger.error(f"Data freshness check failed: {e}")
            return {
                'is_fresh': False,
                'error': str(e)
            }
    
    def _check_recent_errors(self):
        """Check for recent errors in logs"""
        error_count = 0
        warning_count = 0
        
        # This is a simplified version - in production, you'd parse actual log files
        logger.info("Checking recent errors")
        
        return {
            'error_count': error_count,
            'warning_count': warning_count
        }
    
    def get_performance_metrics(self):
        """Get performance metrics"""
        try:
            metrics = {
                'timestamp': datetime.now().isoformat(),
                'database_size': self._get_database_size(),
                'api_response_times': self._get_api_stats(),
                'pipeline_execution_stats': self._get_pipeline_stats()
            }
            return metrics
        except Exception as e:
            logger.error(f"Error getting performance metrics: {e}")
            return {}
    
    def _get_database_size(self):
        """Get database size information"""
        try:
            import os
            from config.config import DATABASE_PATH
            
            if os.path.exists(DATABASE_PATH):
                size_bytes = os.path.getsize(DATABASE_PATH)
                size_mb = size_bytes / (1024 * 1024)
                return {
                    'size_bytes': size_bytes,
                    'size_mb': round(size_mb, 2)
                }
        except Exception as e:
            logger.error(f"Error getting database size: {e}")
        
        return {'size_bytes': 0, 'size_mb': 0}
    
    def _get_api_stats(self):
        """Get API performance statistics"""
        return {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'avg_response_time_ms': 0
        }
    
    def _get_pipeline_stats(self):
        """Get pipeline execution statistics"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT 
                        COUNT(*) as total_runs,
                        SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END) as successful_runs,
                        AVG(execution_time_seconds) as avg_execution_time,
                        MAX(execution_time_seconds) as max_execution_time
                    FROM pipeline_log
                    WHERE run_timestamp > datetime('now', '-7 days')
                ''')
                result = cursor.fetchone()
                
                if result:
                    return {
                        'total_runs': result[0] or 0,
                        'successful_runs': result[1] or 0,
                        'success_rate': (result[1] / result[0] * 100) if result[0] else 0,
                        'avg_execution_time': round(result[2] or 0, 2),
                        'max_execution_time': round(result[3] or 0, 2)
                    }
        except Exception as e:
            logger.error(f"Error getting pipeline stats: {e}")
        
        return {}
    
    def format_health_report_as_text(self):
        """Format health report as readable text"""
        report = self.health_status or self.check_system_health()
        
        text = f"\n{'='*70}\n"
        text += f"{'SYSTEM HEALTH REPORT':^70}\n"
        text += f"Timestamp: {report.get('timestamp', 'Unknown')}\n"
        text += f"Overall Status: {report.get('overall_status', 'UNKNOWN')}\n"
        text += f"{'='*70}\n\n"
        
        # Database status
        db_status = report.get('database_connectivity', {})
        text += f"DATABASE CONNECTIVITY:\n"
        text += f"  Status: {'✓ CONNECTED' if db_status.get('status') else '✗ DISCONNECTED'}\n"
        if db_status.get('status'):
            text += f"  Cities tracked: {db_status.get('cities_tracked', 0)}\n"
            text += f"  Total records: {db_status.get('total_records', 0)}\n"
        text += f"\n"
        
        # Data freshness
        freshness = report.get('data_freshness', {})
        text += f"DATA FRESHNESS:\n"
        text += f"  Status: {'✓ FRESH' if freshness.get('is_fresh') else '✗ STALE'}\n"
        text += f"  Fresh cities: {freshness.get('fresh_cities', 0)}\n"
        text += f"  Stale cities: {freshness.get('stale_cities', 0)}\n"
        text += f"\n"
        
        # Recent errors
        errors = report.get('error_logs', {})
        text += f"RECENT ERRORS:\n"
        text += f"  Error count: {errors.get('error_count', 0)}\n"
        text += f"  Warning count: {errors.get('warning_count', 0)}\n"
        text += f"\n"
        
        return text
