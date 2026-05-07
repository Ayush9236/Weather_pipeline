"""
Scheduler module for Weather Data Pipeline System
"""
import schedule
import time
import logging
import threading
from datetime import datetime
from src.etl_pipeline import ETLPipeline
from config.config import SCHEDULER_INTERVAL, SCHEDULER_ENABLED, LOG_FORMAT

logging.basicConfig(format=LOG_FORMAT)
logger = logging.getLogger(__name__)


class PipelineScheduler:
    """Manages scheduled execution of the ETL pipeline"""
    
    def __init__(self, interval_minutes=SCHEDULER_INTERVAL):
        self.interval = interval_minutes
        self.is_running = False
        self.scheduler_thread = None
        self.execution_history = []
    
    def schedule_job(self):
        """Schedule the pipeline job"""
        schedule.every(self.interval).minutes.do(self.execute_pipeline)
        logger.info(f"Pipeline scheduled to run every {self.interval} minutes")
    
    def execute_pipeline(self):
        """Execute the ETL pipeline"""
        try:
            logger.info(f"Executing pipeline at {datetime.now()}")
            pipeline = ETLPipeline()
            report = pipeline.run()
            
            # Store execution history
            self.execution_history.append({
                'timestamp': datetime.now().isoformat(),
                'report': report
            })
            
            logger.info(f"Pipeline execution report: {report}")
            
        except Exception as e:
            logger.error(f"Error executing pipeline: {e}")
    
    def run_scheduler(self):
        """Run the scheduler in a loop"""
        logger.info("Scheduler started")
        self.is_running = True
        
        while self.is_running:
            try:
                schedule.run_pending()
                time.sleep(1)
            except Exception as e:
                logger.error(f"Scheduler error: {e}")
    
    def start(self, daemon=True):
        """Start the scheduler in a separate thread"""
        if self.is_running:
            logger.warning("Scheduler is already running")
            return
        
        self.schedule_job()
        self.scheduler_thread = threading.Thread(target=self.run_scheduler, daemon=daemon)
        self.scheduler_thread.start()
        logger.info("Scheduler thread started")
    
    def stop(self):
        """Stop the scheduler"""
        self.is_running = False
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        logger.info("Scheduler stopped")
    
    def get_execution_history(self, limit=10):
        """Get recent execution history"""
        return self.execution_history[-limit:]
    
    def get_next_run_time(self):
        """Get next scheduled run time"""
        if schedule.get_jobs():
            return schedule.get_jobs()[0].next_run
        return None
    
    def run_once(self):
        """Run the pipeline once immediately"""
        logger.info("Running pipeline once")
        self.execute_pipeline()
