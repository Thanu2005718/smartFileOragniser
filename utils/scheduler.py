# utils/scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
from loguru import logger

class FileScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.jobs = []
        self.scheduler.start()
        logger.success("Scheduler started!")

    def add_daily_job(self, organizer, hour: int = 9, minute: int = 0):
        """Schedule daily auto-organization at specific time."""
        job = self.scheduler.add_job(
            func=organizer.organize,
            trigger=CronTrigger(hour=hour, minute=minute),
            id="daily_organize",
            name=f"Daily Organization at {hour:02d}:{minute:02d}",
            replace_existing=True
        )
        self.jobs.append(job)
        logger.success(
            f"Daily job scheduled at {hour:02d}:{minute:02d}"
        )
        return job

    def add_interval_job(self, organizer, hours: int = 1):
        """Schedule organization every X hours."""
        job = self.scheduler.add_job(
            func=organizer.organize,
            trigger=IntervalTrigger(hours=hours),
            id="interval_organize",
            name=f"Organize Every {hours} Hour(s)",
            replace_existing=True
        )
        self.jobs.append(job)
        logger.success(f"Interval job scheduled every {hours} hour(s)")
        return job

    def remove_job(self, job_id: str):
        """Remove a scheduled job."""
        try:
            self.scheduler.remove_job(job_id)
            logger.info(f"Job {job_id} removed!")
        except Exception as e:
            logger.error(f"Error removing job: {e}")

    def get_jobs(self) -> list:
        """Get list of all scheduled jobs."""
        jobs_info = []
        for job in self.scheduler.get_jobs():
            jobs_info.append({
                "id": job.id,
                "name": job.name,
                "next_run": str(job.next_run_time),
            })
        return jobs_info

    def pause_all(self):
        """Pause all scheduled jobs."""
        self.scheduler.pause()
        logger.info("All jobs paused!")

    def resume_all(self):
        """Resume all scheduled jobs."""
        self.scheduler.resume()
        logger.info("All jobs resumed!")

    def stop(self):
        """Stop the scheduler completely."""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped!")