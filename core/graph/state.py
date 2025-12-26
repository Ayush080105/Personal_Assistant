from typing import TypedDict, Optional, Dict, Any

class AssistantState(TypedDict):
    user_input: str
    intent: Optional[str]
    tool_to_call: Optional[str]
    tool_args: Optional[Dict[str, Any]]
    tool_result: Optional[Any]
    response: Optional[str]
    google_creds: Optional[Dict[str, Any]]
