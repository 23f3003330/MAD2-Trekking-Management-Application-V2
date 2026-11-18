from celery import Celery
from celery.schedules import crontab

# redis db 0 = task queue, db 1 = task results store karne ke liye
celery = Celery(
    "trek",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/1",
)

celery.conf.timezone = "Asia/Kolkata"

# celery beat ye schedule dekh ke tasks chalata hai
celery.conf.beat_schedule = {
    # roz subah 8 baje
    "daily-trek-reminder": {
        "task": "tasks.daily_reminder",
        "schedule": crontab(hour=8, minute=0),
    },
    # har mahine ki 1 tareekh subah 9 baje
    "monthly-admin-report": {
        "task": "tasks.monthly_report",
        "schedule": crontab(day_of_month=1, hour=9, minute=0),
    },
}

# for demo video - uncomment these 2 lines so both jobs run every minute
# celery.conf.beat_schedule["daily-trek-reminder"]["schedule"] = crontab()
# celery.conf.beat_schedule["monthly-admin-report"]["schedule"] = crontab()
