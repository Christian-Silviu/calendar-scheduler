import json
from anthropic import Anthropic
from dotenv import load_dotenv
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from datetime import date
import os

SCOPES = ["https://www.googleapis.com/auth/calendar"]

load_dotenv()

client = Anthropic()
today = date.today().strftime("%Y-%m-%d")

def get_calendar_service():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return build("calendar", "v3", credentials=creds)

def parse_event(user_input):
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        system=f"""You are a calendar assistant. Extract event details from the user's message and return ONLY a JSON object with these fields:
        - title: string
        - date: string in YYYY-MM-DD format
        - start_time: string in HH:MM format (24 hour)
        - duration_minutes: integer
        - description: string (empty string if none)
        
        Today's date is {today}.
        If any required information is missing or ambiguous, set that field to null.
        Return ONLY the JSON object, no other text.""",
        messages=[
            {"role": "user", "content": user_input}
        ]
    )
    raw = response.content[0].text
    raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(raw)

def confirm_event(event):
    title = event["title"]
    date = event["date"]
    start_time = event["start_time"]
    duration = event["duration_minutes"]
    description = event["description"]
    event_details = f"Event: {title}\nDate: {date}\nTime: {start_time}\nLength: {duration} Minutes" if description == "" else f"Event: {title}\nDate: {date}\nTime: {start_time}\nLength: {duration} Minutes\nDescription:{description}"
    print(event_details)
    confirmed = input("Does this look correct? (y/n): ")
    if confirmed.lower() == "y":
        return True
    return False

def create_event(service, event):
    combined_date = f"{event['date']}T{event['start_time']}:00"
    start_date = datetime.strptime(combined_date, "%Y-%m-%dT%H:%M:%S")
    end_date = start_date + timedelta(minutes=event["duration_minutes"])
    end_date_str = end_date.strftime("%Y-%m-%dT%H:%M:%S")
    event_dict = {
        "summary": event["title"],
        "start": {
            "dateTime": combined_date,
            "timeZone": "America/Toronto"
        },
        "end": {
            "dateTime": end_date_str,
            "timeZone": "America/Toronto"
        },
        "description": event["description"]
    }
    service.events().insert(calendarId="primary", body=event_dict).execute()
    print("Event created successfully!")

service = get_calendar_service()
while True:
    while True:
        user_input = input("What would you like to schedule? ")
        event = parse_event(user_input)
        if event["title"] is None or event["date"] is None or event["start_time"] is None or event["duration_minutes"] is None:
            print("Missing some details, please include a title, date, time and duration.")
            continue
        break
    if confirm_event(event):
        create_event(service, event)
    else:
        print("Cancelled.")
    again = input("Would you like to schedule another event? (y/n): ")
    if again.lower() != "y":
        break
