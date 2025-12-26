from datetime import datetime
import pytz

def get_time_context(timezone: str = "Asia/Kolkata") -> dict:
    tz = pytz.timezone(timezone)
    now = datetime.now(tz)

    return {
        "current_datetime": now.isoformat(),
        "current_date": now.date().isoformat(),
        "current_time": now.time().strftime("%H:%M"),
        "timezone": timezone,
        "day_of_week": now.strftime("%A"),
    }
