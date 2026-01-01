import os
import datetime
from utils_time import transform_google

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

def connect_google():
    GOOGLE_CREDENTIALS_FILE = os.environ.get("GOOGLE_CREDENTIALS_FILE")
    if GOOGLE_CREDENTIALS_FILE is None:
        print("Error: GOOGLE_CREDENTIALS_FILE environment variable not set")
        # sys.exit(1)
    # credentials_path = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
    return authenticate_google_calendar(GOOGLE_CREDENTIALS_FILE)


def authenticate_google_calendar(credentials):
  """Authenticate the user and return the Google Calendar service."""
  # Google Calendar API scopes
  SCOPES = ['https://www.googleapis.com/auth/calendar']
  
  creds = None
  # Token file stores the user's access and refresh tokens
  if os.path.exists('token.json'):
      creds = Credentials.from_authorized_user_file('token.json', SCOPES)
  # If no valid credentials are available, prompt the user to log in
  if not creds or not creds.valid:
      if creds and creds.expired and creds.refresh_token:
          creds.refresh(Request())
      else:
          # flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
          flow = InstalledAppFlow.from_client_secrets_file(credentials, SCOPES)
          creds = flow.run_local_server(port=0)
      # Save the credentials for future use
      with open('token.json', 'w') as token:
          token.write(creds.to_json())
  return build('calendar', 'v3', credentials=creds)


# def create_calendar_event(service, calendar_id, event):
#     created_event = service.events().insert(calendarId=calendar_id, body=event).execute()
#     print(f"Event created: {created_event.get('htmlLink')}")
#     return created_event.get('htmlLink')


def list_calendar_events(service, calendar_id, start_time, end_time, single_events=True, orderBy='startTime'):
    events_result = service.events().list(
        calendarId=calendar_id,
        timeMin=start_time,
        timeMax=end_time,
        singleEvents=single_events,
        orderBy=orderBy
    ).execute()
    return events_result.get('items', [])


# def get_datetime(date_str, time_str):
#     # Create a timezone object (assuming "Europe/Lisbon")
#     tz = ZoneInfo("Europe/Lisbon")
#     dt = datetime.datetime.strptime(date_str + "T" + time_str, "%Y-%m-%dT%H:%M")
#     # Convert str_date to datetime objects in the specified timezone
#     return tz.localize(dt)


def event_exists(service, calendar_id, event_data, tz):
    """Check if an event with the same details already exists."""

    # Convert scraped event start and end times to datetime objects in the specified timezone
    # scraped_start_time = get_datetime(event["Date"], event["StartTime"])
    # scraped_end_time = get_datetime(event["Date"], event["EndTime"])
    start = transform_google(event_data["Date"], event_data["StartTime"], tz)
    end = transform_google(event_data["Date"], event_data["EndTime"], tz)

    # Query existing events in the time range (with timezone adjustments)
    events = list_calendar_events(
        service,
        calendar_id=calendar_id,
        start_time=start.isoformat(),
        end_time=end.isoformat(),
    )

    # Check for matching events
    for event in events:
        if event["summary"] == f"{event_data['Disciplina']} - {event_data['Evento']}":
            print(f"Duplicate event found: {event.get('htmlLink')}")
            return True  # Event exists

    return False  # No duplicate found


def create_event_google(service, calendar_id, event_data, tz):
    """Create a Google Calendar event, avoiding duplicates."""
    if event_exists(service, calendar_id, event_data, tz):
        print("Event already exists, skipping creation.")
        return

    event = {
        "summary": f"{event_data['Disciplina']} - {event_data['Evento']}",
        "description": f"Professor: {event_data['Professor']}",
        "start": {
            "dateTime": f"{event_data['Date']}T{event_data['StartTime']}:00",
            "timeZone": tz,  # Adjust the timezone as needed
        },
        "end": {
            "dateTime": f"{event_data['Date']}T{event_data['EndTime']}:00",
            "timeZone": tz,
        },
    }

    created_event = service.events().insert(
        calendarId=calendar_id, body=event).execute()
    print(f"Event created: {created_event.get('htmlLink')}")
    return created_event.get('htmlLink')

    # return create_calendar_event(service, calendar_id, event)
