from langgraph.graph import StateGraph
from core.graph.state import AssistantState
from core.graph.router import route_tool

from core.nodes.orchestrator import orchestrator_node
from core.nodes.final_response import final_response_node
from core.tools.gmail_tool import gmail_node
from core.tools.calender_tool import calendar_node

def build_graph():
    graph = StateGraph(AssistantState)

    graph.add_node("orchestrator", orchestrator_node)
    graph.add_node("gmail", gmail_node)
    graph.add_node("calendar", calendar_node)
    graph.add_node("final", final_response_node)

    graph.set_entry_point("orchestrator")

    graph.add_conditional_edges(
        "orchestrator",
        route_tool,
        {
            "gmail": "gmail",
            "calendar": "calendar",
            "final": "final",
        },
    )

    graph.add_edge("gmail", "final")
    graph.add_edge("calendar", "final")

    return graph.compile()
