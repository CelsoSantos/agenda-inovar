
import datetime
from zoneinfo import ZoneInfo
import hashlib

def transform_google(date_str, time_str, tz_name):
    tz = ZoneInfo(tz_name)
    dt = datetime.datetime.strptime(
        f"{date_str}T{time_str}", "%Y-%m-%dT%H:%M"
    )
    return dt.replace(tzinfo=tz)

def transform_apple(date_str, time_str, tz_name):
    tz = ZoneInfo(tz_name)
    dt = datetime.datetime.strptime(
        f"{date_str}T{time_str}", "%Y-%m-%dT%H:%M"
    )
    return dt.replace(tzinfo=tz).astimezone(datetime.timezone.utc).replace(tzinfo=None)

def generate_event_uid(event_data):
    key = (
        event_data["Date"]
        + event_data["StartTime"]
        + event_data["Disciplina"]
        + event_data["Evento"]
    )
    return hashlib.sha1(key.encode()).hexdigest()
