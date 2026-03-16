import os
from typing import Dict
import icalendar

from agenda_inovar.services.calendar.apple_client import AppleCalDAV
from agenda_inovar.utils import transform_apple, generate_event_uid

TZ = os.getenv("TIMEZONE", "Europe/Lisbon")


def get_datetime(date_str: str, time_str: str):
    return transform_apple(date_str, time_str, TZ)


def event_exists(client: AppleCalDAV, evt: Dict[str, str]) -> bool:
    """Check if an event with same summary & time exists in iCloud.

    Uses UID-based dedupe where possible, falling back to summary+time check.
    """
    summary = f"{evt['Disciplina']} - {evt['Evento']}"
    start_dt = get_datetime(evt["Date"], evt["StartTime"])
    end_dt = get_datetime(evt["Date"], evt["EndTime"])

    # Compute a reproducible UID used by other clients
    uid = generate_event_uid(evt)

    results = client.calendar.search(start=start_dt, end=end_dt)
    for event_object in results:
        raw_ics = event_object.data
        cal = icalendar.Calendar.from_ical(raw_ics)
        for component in cal.walk():
            if component.name == "VEVENT":
                existing_summary = str(component.get("SUMMARY"))
                existing_start = component.get("DTSTART").dt
                existing_end = component.get("DTEND").dt
                existing_uid = component.get("UID")

                # UID-based dedupe (preferred)
                if existing_uid is not None and str(existing_uid) == uid:
                    print("Duplicate Apple event found by UID:", existing_uid)
                    return True

                # Fallback: exact summary + time match
                if (
                    existing_summary == summary
                    and existing_start == start_dt
                    and existing_end == end_dt
                ):
                    print("Duplicate Apple event found:", existing_summary)
                    return True
    return False


def create_event(client: AppleCalDAV, evt: Dict[str, str]):
    """Create an Apple Calendar event unless it already exists."""
    if event_exists(client, evt):
        print("Apple event already exists. Skipping.")
        return None

    summary = f"{evt['Disciplina']} - {evt['Evento']}"
    description = f"Professor: {evt['Professor']}"
    start_dt = get_datetime(evt["Date"], evt["StartTime"])
    end_dt = get_datetime(evt["Date"], evt["EndTime"])

    # Use UID generated from event data to help future dedupe
    uid = generate_event_uid(evt)

    return client.add_event(summary=summary, starts=start_dt, ends=end_dt, description=description, uid=uid)
