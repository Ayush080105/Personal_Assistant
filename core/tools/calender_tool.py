from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from core.graph.state import AssistantState


def calendar_node(state: AssistantState):
    creds = Credentials(**state["google_creds"])
    service = build("calendar", "v3", credentials=creds)

    args = state.get("tool_args", {}) or {}

    action = args.get("action", "list_events")  # 👈 SAFE DEFAULT

    if action == "create_event":
        event_body = {
            "summary": args.get("summary"),
            "start": {
                "dateTime": args.get("start.dateTime"),
                "timeZone": args.get("timeZone"),
            },
            "end": {
                "dateTime": args.get("end.dateTime"),
                "timeZone": args.get("timeZone"),
            },
        }
        event = service.events().insert(
            calendarId="primary",
            body=event_body
        ).execute()

        return {
            "tool_result": event,
            "tool_used": "calendar.create_event"
        }

    if action == "list_events":
        events = service.events().list(
            calendarId="primary",
            maxResults=5,
            singleEvents=True,
            orderBy="startTime"
        ).execute()

        return {
            "tool_result": events,
            "tool_used": "calendar.list_events"
        }

    return {
        "tool_result": f"Unknown calendar action: {action}",
        "tool_used": "calendar"
    }
