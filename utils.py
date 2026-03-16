import datetime
from zoneinfo import ZoneInfo
import hashlib
from typing import Dict


def transform_google(date_str: str, time_str: str, tz_name: str) -> datetime.datetime:
    tz = ZoneInfo(tz_name)
    dt = datetime.datetime.strptime(f"{date_str}T{time_str}", "%Y-%m-%dT%H:%M")
    return dt.replace(tzinfo=tz)


def transform_apple(date_str: str, time_str: str, tz_name: str) -> datetime.datetime:
    tz = ZoneInfo(tz_name)
    dt = datetime.datetime.strptime(f"{date_str}T{time_str}", "%Y-%m-%dT%H:%M")
    local = dt.replace(tzinfo=tz)
    utc = local.astimezone(datetime.timezone.utc)
    # Apple search expects naive UTC
    return utc.replace(tzinfo=None)


def generate_event_uid(event_data: Dict[str, str]) -> str:
    key = (
        event_data.get("Date", "")
        + event_data.get("StartTime", "")
        + event_data.get("Disciplina", "")
        + event_data.get("Evento", "")
    )
    return hashlib.sha1(key.encode()).hexdigest()
