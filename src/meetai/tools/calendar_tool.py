"""Create Google Calendar events for tasks that have a due date.

On first run this opens a browser for OAuth consent and caches the result in
token.json. Requires credentials.json (Desktop OAuth client) in the project root.
"""

import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from meetai.models import MeetingTask

SCOPES = ["https://www.googleapis.com/auth/calendar.events"]
TOKEN_PATH = Path("token.json")
CREDENTIALS_PATH = Path("credentials.json")


def _get_service():
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
    return build("calendar", "v3", credentials=creds)


def create_calendar_events(tasks: list[MeetingTask]) -> list[str]:
    """Create an all-day event per task with a due_date. Returns event links."""
    dated = [t for t in tasks if t.due_date]
    if not dated:
        return []

    service = _get_service()
    calendar_id = os.environ.get("GOOGLE_CALENDAR_ID", "primary")
    links: list[str] = []

    for t in dated:
        description = t.description
        if t.assignee:
            description += f"\n\nAssignee: {t.assignee}"
        event = {
            "summary": t.name,
            "description": description,
            # All-day event: end date is exclusive, so same start/end is fine for a 1-day marker.
            "start": {"date": t.due_date},
            "end": {"date": t.due_date},
        }
        created = service.events().insert(calendarId=calendar_id, body=event).execute()
        links.append(created.get("htmlLink", ""))

    return links
