
import os
import icalendar
import caldav
from utils_time import transform_apple, generate_event_uid

def connect_apple():
    client = caldav.DAVClient(
        url="https://caldav.icloud.com/",
        username=os.getenv("APPLE_ID"),
        password=os.getenv("APPLE_APP_PASSWORD"),
        # calendar_name=os.getenv("APPLE_CALENDAR_NAME", "Inovar"),
    )
    # client.connect()
    return client

def create_event_apple(client, calendar, event_data, tz):
    uid = generate_event_uid(event_data)
    start = transform_apple(event_data["Date"], event_data["StartTime"], tz)
    end = transform_apple(event_data["Date"], event_data["EndTime"], tz)

    # dedup via UID
    for ev in calendar.search(start=start, end=end):
        cal = icalendar.Calendar.from_ical(ev.data)
        for comp in cal.walk("VEVENT"):
            if str(comp.get("UID")) == uid:
                return None

    return client.create_event(
        summary=f"{event_data['Disciplina']} - {event_data['Evento']}",
        starts=start,
        ends=end,
        description=f"Professor: {event_data['Professor']}",
        uid=uid,
    )


def find_or_create_apple_calendar(client, calendar_name):
    principal = client.principal()
    calendars = principal.calendars()

    for calendar in calendars:
        if calendar.name == calendar_name:
            return calendar

    # If not found, create a new calendar
    new_calendar = principal.make_calendar(name=calendar_name)
    return new_calendar
