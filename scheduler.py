import logging

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from bot import run_report
from config import scheduler_cfg

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    scheduler = BlockingScheduler()

    trigger = CronTrigger(
        hour=scheduler_cfg.cron_hour,
        minute=scheduler_cfg.cron_minute,
        day_of_week=scheduler_cfg.cron_day_of_week,
    )

    scheduler.add_job(run_report, trigger=trigger, id="snowflake_report")
    logger.info(
        "Scheduler started: running at %s:%s on %s",
        scheduler_cfg.cron_hour,
        scheduler_cfg.cron_minute,
        scheduler_cfg.cron_day_of_week,
    )

    try:
        scheduler.start()
    except KeyboardInterrupt:
        logger.info("Scheduler stopped")
        scheduler.shutdown()


if __name__ == "__main__":
    main()
