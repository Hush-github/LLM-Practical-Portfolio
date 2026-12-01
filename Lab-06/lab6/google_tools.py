import base64
import json
import re
from datetime import datetime, time, timedelta
from email.message import EmailMessage
from . import config

SCOPES = ['https://www.googleapis.com/auth/calendar',
          'https://www.googleapis.com/auth/spreadsheets',
          'https://www.googleapis.com/auth/documents',
          'https://www.googleapis.com/auth/gmail.send']


def authenticate(interactive=False):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    creds = Credentials.from_authorized_user_file(str(config.TOKEN), SCOPES) if config.TOKEN.exists() else None
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        if not interactive:
            raise RuntimeError('Google authentication required: run python google_auth.py first.')
        if not config.CREDENTIALS.exists():
            raise FileNotFoundError('Add your Google desktop OAuth credentials.json.')
        creds = InstalledAppFlow.from_client_secrets_file(str(config.CREDENTIALS), SCOPES).run_local_server(port=0)
    config.TOKEN.write_text(creds.to_json(), encoding='utf-8')
    return creds


def service(name, version):
    from googleapiclient.discovery import build
    return build(name, version, credentials=authenticate(), cache_discovery=False)


def parse_time(value):
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    return dt.replace(tzinfo=config.TZ) if dt.tzinfo is None else dt.astimezone(config.TZ)


def interval(start, end):
    first, last = parse_time(start), parse_time(end)
    if last <= first:
        raise ValueError('End must be after start.')
    return first.isoformat(), last.isoformat()


def calendar_events(start: str, end: str) -> str:
    """List calendar events in an ISO 8601 start/end interval; local timezone if offset omitted."""
    start, end = interval(start, end)
    api = service('calendar', 'v3')
    items, token = [], None
    while True:
        page = api.events().list(calendarId=config.CALENDAR_ID, timeMin=start, timeMax=end,
                                 singleEvents=True, orderBy='startTime', pageToken=token).execute()
        items.extend({k: e.get(k) for k in ('id', 'summary', 'start', 'end')} for e in page.get('items', []))
        token = page.get('nextPageToken')
        if not token:
            break
    return json.dumps(items, ensure_ascii=False) if items else 'No calendar events in this interval.'


def today_schedule() -> str:
    """List all calendar events today in the configured timezone."""
    start = datetime.combine(datetime.now(config.TZ).date(), time.min, config.TZ)
    return calendar_events(start.isoformat(), (start + timedelta(days=1)).isoformat())


def busy_periods(start, end):
    start, end = interval(start, end)
    response = service('calendar', 'v3').freebusy().query(body={
        'timeMin': start, 'timeMax': end, 'items': [{'id': config.CALENDAR_ID}]}).execute()
    result = response['calendars'][config.CALENDAR_ID]
    if result.get('errors'):
        raise RuntimeError('Calendar availability could not be verified.')
    return result.get('busy', [])


def check_availability(start: str, end: str) -> str:
    """Check Google Calendar availability and return free and busy intervals between ISO timestamps."""
    start, end = interval(start, end)
    busy = busy_periods(start, end)
    cursor, stop = parse_time(start), parse_time(end)
    free = []
    for item in sorted(busy, key=lambda x: parse_time(x['start'])):
        a, b = max(cursor, parse_time(item['start'])), min(stop, parse_time(item['end']))
        if a > cursor:
            free.append({'start': cursor.isoformat(), 'end': a.isoformat()})
        cursor = max(cursor, b)
    if cursor < stop:
        free.append({'start': cursor.isoformat(), 'end': stop.isoformat()})
    return json.dumps({'busy': busy, 'free': free})


def create_event(title: str, start: str, end: str, description: str = '') -> str:
    """Create a Google Calendar event at the ISO start and end times."""
    start, end = interval(start, end)
    if not title.strip():
        raise ValueError('Event title is required.')
    if busy_periods(start, end):
        raise ValueError('Time is busy; event was not created.')
    event = service('calendar', 'v3').events().insert(calendarId=config.CALENDAR_ID, body={
        'summary': title, 'description': description,
        'start': {'dateTime': start, 'timeZone': str(config.TZ)},
        'end': {'dateTime': end, 'timeZone': str(config.TZ)}}).execute()
    return json.dumps({'event_id': event['id'], 'title': event.get('summary'), 'link': event.get('htmlLink')})


def sheet_range():
    if not config.SHEET_ID:
        raise ValueError('Set GOOGLE_SPREADSHEET_ID in .env.')
    return "'" + config.SHEET_TAB.replace("'", "''") + "'"


def sheet_rows():
    result = service('sheets', 'v4').spreadsheets().values().get(
        spreadsheetId=config.SHEET_ID, range=sheet_range()+'!A:E').execute()
    rows = result.get('values', [])
    if not rows or rows[0] != ['student_id', 'name', 'email', 'programme', 'status']:
        raise ValueError('Student sheet must contain the five required headers in A1:E1.')
    return rows


def find_student(student_id: str) -> str:
    """Read one student record from Google Sheets using the exact student ID."""
    rows = sheet_rows()
    matches = [dict(zip(rows[0], (r+['']*5)[:5])) for r in rows[1:] if r and r[0] == student_id]
    return json.dumps(matches, ensure_ascii=False) if matches else 'Student not found.'


def update_student(student_id, field, value):
    rows = sheet_rows()
    if field not in rows[0][1:]:
        raise ValueError('Field must be name, email, programme or status.')
    matches = [i for i, r in enumerate(rows[1:], 2) if r and r[0] == student_id]
    if len(matches) != 1:
        raise ValueError('Student ID must match exactly one record.')
    cell = chr(65+rows[0].index(field)) + str(matches[0])
    service('sheets', 'v4').spreadsheets().values().update(spreadsheetId=config.SHEET_ID,
        range=sheet_range()+'!'+cell, valueInputOption='RAW', body={'values': [[value]]}).execute()
    return f'Updated {student_id}: {field} = {value}'


def generate_document(title, content):
    if not title.strip() or not content.strip():
        raise ValueError('Title and content are required.')
    docs = service('docs', 'v1').documents()
    doc = docs.create(body={'title': title}).execute()
    doc_id = doc['documentId']
    docs.batchUpdate(documentId=doc_id, body={'requests': [{'insertText': {'location': {'index': 1}, 'text': content}}]}).execute()
    return f'Document created: https://docs.google.com/document/d/{doc_id}/edit'


def send_notification(recipient, subject, body):
    if not re.fullmatch(r'[^\s@,;]+@[^\s@,;]+\.[^\s@,;]+', recipient):
        raise ValueError('Supply one valid email address.')
    msg = EmailMessage()
    msg['To'], msg['Subject'] = recipient, subject
    msg.set_content(body)
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    result = service('gmail', 'v1').users().messages().send(userId='me', body={'raw': raw}).execute()
    return f'Notification sent. Message ID: {result["id"]}'
