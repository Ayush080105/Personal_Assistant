import base64
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from core.graph.state import AssistantState


def gmail_node(state: AssistantState):
    creds = Credentials(**state["google_creds"])
    service = build("gmail", "v1", credentials=creds)

    args = state.get("tool_args", {}) or {}

    action = args.get("action", "list")  # 👈 DEFAULT ACTION

    if action == "list":
        result = service.users().messages().list(
            userId="me",
            q=args.get("query", "")
        ).execute()

        return {
            "tool_result": result,
            "tool_used": "gmail.list"
        }

    if action == "search":
        # Search is similar to list with query
        result = service.users().messages().list(
            userId="me",
            q=args.get("query", "")
        ).execute()

        return {
            "tool_result": result,
            "tool_used": "gmail.search"
        }

    if action == "read":
        message_id = args.get("message_id")
        if not message_id:
            return {
                "tool_result": "Message ID required for read action",
                "tool_used": "gmail"
            }

        message = service.users().messages().get(
            userId="me",
            id=message_id,
            format="full"
        ).execute()

        # Decode the message body
        payload = message.get("payload", {})
        body = ""
        if "parts" in payload:
            for part in payload["parts"]:
                if part.get("mimeType") == "text/plain":
                    data = part.get("body", {}).get("data", "")
                    if data:
                        body = base64.urlsafe_b64decode(data).decode("utf-8")
                        break
        else:
            data = payload.get("body", {}).get("data", "")
            if data:
                body = base64.urlsafe_b64decode(data).decode("utf-8")

        result = {
            "id": message.get("id"),
            "threadId": message.get("threadId"),
            "labelIds": message.get("labelIds", []),
            "snippet": message.get("snippet"),
            "body": body
        }

        return {
            "tool_result": result,
            "tool_used": "gmail.read"
        }

    return {
        "tool_result": f"Unknown Gmail action: {action}",
        "tool_used": "gmail"
    }
