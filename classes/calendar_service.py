
import os
from libs import lib_google, lib_apple

class CalendarService:
    def __init__(self):
        self.type = os.getenv("CALENDAR_TYPE", "GOOGLE").upper()
        self.tz = os.getenv("TIMEZONE", "Europe/Lisbon")

        if self.type == "GOOGLE":
            self.service = lib_google.connect_google()
            self.calendar_id = os.getenv("GOOGLE_CALENDAR_ID")
        elif self.type == "APPLE":
            self.client = lib_apple.connect_apple()
            self.calendar = lib_apple.find_or_create_apple_calendar(
                self.client,
                os.getenv("APPLE_CALENDAR_NAME", "Inovar"),
            )
        else:
            raise ValueError("Unsupported CALENDAR_TYPE")

    def create_event(self, event_data):
        if self.type == "GOOGLE":
            return lib_google.create_event_google(
                self.service,
                self.calendar_id,
                event_data,
                self.tz,
            )

        if self.type == "APPLE":
            return lib_apple.create_event_apple(
                self.client,
                self.calendar,
                event_data,
                self.tz,
            )
