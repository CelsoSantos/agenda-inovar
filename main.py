
from classes.calendar_service import CalendarService
from libs.lib_inovar import get_inovar_events

calendar = CalendarService()

events = get_inovar_events()

for event in events:
    calendar.create_event(event)
