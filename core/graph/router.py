from core.graph.state import AssistantState

def route_tool(state: AssistantState) -> str:
    if state.get("tool_to_call") == "gmail":
        return "gmail"
    if state.get("tool_to_call") == "calendar":
        return "calendar"
    return "final"
