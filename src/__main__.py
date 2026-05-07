"""
Main application module for Weather Data Pipeline System
"""
import logging
import sys
from datetime import datetime
from src.etl_pipeline import ETLPipeline
from src.scheduler import PipelineScheduler
from src.reporter import ReportGenerator
from src.monitor import HealthMonitor
from config.config import LOG_FORMAT, SCHEDULER_ENABLED, API_KEY_CONFIGURED, DEMO_MODE, DEMO_MODE_ENABLED

logging.basicConfig(format=LOG_FORMAT, level=logging.INFO)
logger = logging.getLogger(__name__)


class WeatherPipelineApp:
    """Main application class"""
    
    def __init__(self):
        self.pipeline = ETLPipeline()
        self.scheduler = PipelineScheduler()
        self.reporter = ReportGenerator()
        self.monitor = HealthMonitor()
        self.is_running = False
    
    def initialize(self):
        """Initialize the application"""
        try:
            logger.info("Initializing Weather Data Pipeline System")
            
            # Initialize cities in database
            self.pipeline.initialize_cities()

            if not API_KEY_CONFIGURED:
                if DEMO_MODE_ENABLED and DEMO_MODE:
                    logger.warning("No API key configured. Starting in demo mode with generated weather data.")
                else:
                    logger.error("OPENWEATHER_API_KEY is not configured. Create config/.env from config/.env.example and add your API key.")
                    return False
            
            # Test API connection
            logger.info("Testing API connection...")
            if self.pipeline.api_client.test_connection():
                logger.info("✓ API connection successful")
            else:
                logger.error("✗ API connection failed - check your API key")
                return False
            
            logger.info("Application initialization complete")
            
        except Exception as e:
            logger.error(f"Error during initialization: {e}")
            return False
        
        return True
    
    def start(self):
        """Start the application"""
        try:
            if not self.initialize():
                logger.error("Initialization failed")
                return False
            
            logger.info("Starting Weather Data Pipeline System")
            self.is_running = True
            
            if SCHEDULER_ENABLED:
                logger.info("Starting scheduler...")
                self.scheduler.start(daemon=True)
                self.print_startup_message()
                
                # Keep the application running
                try:
                    while self.is_running:
                        import time
                        time.sleep(1)
                except KeyboardInterrupt:
                    logger.info("Shutdown signal received")
                    self.stop()
            else:
                logger.info("Scheduler is disabled, running pipeline once")
                self.run_once()
            
            return True
            
        except Exception as e:
            logger.error(f"Error starting application: {e}")
            return False
    
    def stop(self):
        """Stop the application"""
        try:
            logger.info("Stopping Weather Data Pipeline System")
            self.is_running = False
            self.scheduler.stop()
            logger.info("Application stopped successfully")
        except Exception as e:
            logger.error(f"Error stopping application: {e}")
    
    def run_once(self):
        """Run the pipeline once"""
        try:
            logger.info("Running pipeline once")
            report = self.pipeline.run()
            self.display_pipeline_report(report)
            return True
        except Exception as e:
            logger.error(f"Error running pipeline: {e}")
            return False
    
    def display_system_status(self):
        """Display current system status"""
        try:
            print("\n" + "="*70)
            print("WEATHER DATA PIPELINE SYSTEM STATUS")
            print("="*70 + "\n")
            
            # System info
            print(f"📊 SYSTEM STATUS: {'RUNNING' if self.is_running else 'STOPPED'}")
            print(f"⏰ Last Run: {datetime.now()}")
            
            # Health check
            health = self.monitor.check_system_health()
            print(f"✅ System Health: {health.get('overall_status', 'UNKNOWN')}")
            
            # Database stats
            db_stats = self.reporter.db_manager.get_database_statistics()
            print(f"📈 Records Processed: {db_stats.get('total_records', 0)}")
            
            # Generate and display summary report
            summary_report = self.reporter.generate_summary_report()
            if summary_report:
                print(self.reporter.format_report_as_text(summary_report))
            
            # Display alerts
            alerts_report = self.reporter.generate_alerts_report()
            if alerts_report:
                print(self.reporter.format_report_as_text(alerts_report))
            
            print(f"🔄 NEXT SCHEDULED RUN: {self.scheduler.get_next_run_time()}")
            print("="*70 + "\n")
            
        except Exception as e:
            logger.error(f"Error displaying status: {e}")
    
    def print_startup_message(self):
        """Print startup message"""
        print("\n" + "="*70)
        print("WEATHER DATA PIPELINE SYSTEM - STARTED")
        print("="*70)
        print("\nSystem initialized and running!")
        print(f"Scheduler interval: {self.scheduler.interval} minutes")
        print("\nPress Ctrl+C to stop the application\n")
        print("="*70 + "\n")
    
    def display_pipeline_report(self, report):
        """Display pipeline execution report"""
        if report:
            print("\n" + "="*70)
            print("PIPELINE EXECUTION REPORT")
            print("="*70)
            print(f"Timestamp: {report.get('timestamp')}")
            print(f"Total Processed: {report.get('total_processed')}")
            print(f"Successful: {report.get('successful')}")
            print(f"Failed: {report.get('failed')}")
            print(f"Success Rate: {report.get('success_rate'):.1f}%")
            print(f"Execution Time: {report.get('execution_time'):.2f}s")
            
            if report.get('errors'):
                print(f"\nErrors:")
                for error in report['errors']:
                    print(f"  - {error}")
            
            print("="*70 + "\n")


def main():
    """Main entry point"""
    try:
        app = WeatherPipelineApp()
        if not app.start():
            sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unhandled exception: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
