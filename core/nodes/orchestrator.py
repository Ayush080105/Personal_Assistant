import json
import logging
from langchain_core.messages import HumanMessage
from core.llm.azure_llm import llm
from core.graph.state import AssistantState
from core.utils.time_context import get_time_context

logger = logging.getLogger("orchestrator")
logger.setLevel(logging.INFO)


def orchestrator_node(state: AssistantState):
    logger.info("Orchestrator invoked")
    logger.info("User input: %s", state.get("user_input"))

    # --------------------------------------------------
    # PHASE 2: Tool result exists → summarize for user
    # --------------------------------------------------
    if "tool_result" in state:
        logger.info("Tool result detected, summarizing")

        tool_output = state["tool_result"]
        tool_used = state.get("tool_used", "tool")

        summary_prompt = f"""
You are a personal assistant.

A tool has already been executed.

Tool used: {tool_used}

Tool output:
{tool_output}

Instructions:
- Explain the result clearly to the user
- Be concise and helpful
- Do NOT ask follow-up questions unless something failed
"""

        response = llm.invoke([HumanMessage(content=summary_prompt)])

        logger.info("Summary generated successfully")

        return {
            "response": response.content,
            "tool_used": tool_used,
        }

    # --------------------------------------------------
    # PHASE 1: Decide intent, tool, and arguments
    # --------------------------------------------------
    logger.info("No tool result yet — deciding next action")

    # ✅ IMPORTANT: compute time context PER REQUEST
    time_ctx = get_time_context()

    decision_prompt = f"""
You are a personal assistant that controls tools.

Current date and time context (USE THIS TO RESOLVE RELATIVE TIME):
- Date: {time_ctx["current_date"]}
- Time: {time_ctx["current_time"]}
- Day: {time_ctx["day_of_week"]}
- Timezone: {time_ctx["timezone"]}
- Full ISO timestamp: {time_ctx["current_datetime"]}

Available tools:

1. gmail
   - actions: list, search, read
   - read REQUIRES: message_id

2. calendar
   - actions: create_event, list_events
   - create_event REQUIRES:
     - summary
     - start.dateTime (ISO 8601)
     - end.dateTime (ISO 8601)
     - timeZone

CRITICAL RULES:
- If the user uses imperative language (add, create, schedule, send, book),
  you MUST choose a tool and an action.
- You MUST convert relative times (today, after 1 hour, for 25 minutes)
  into absolute ISO 8601 datetimes using the context above.
- You are NOT allowed to respond with a descriptive or hypothetical answer.
- If no tool is required, set tool_to_call = "none".
-Dont use Markup language use only json.

Respond ONLY in valid JSON:
{{
  "intent": "<short_intent_name>",
  "tool_to_call": "gmail | calendar | none",
  "tool_args": {{
    "action": "<required if tool_to_call != none>",
    "...": "other arguments"
  }}
}}

User request:
{state["user_input"]}
"""

    response = llm.invoke([HumanMessage(content=decision_prompt)])
    logger.debug("Raw LLM response: %s", response.content)

    try:
        parsed = json.loads(response.content)
        pront
    except json.JSONDecodeError:
        logger.error("LLM returned invalid JSON: %s", response.content)
        return {
            "response": "I couldn’t understand the request clearly. Please try rephrasing it."
        }

    tool = parsed.get("tool_to_call", "none")
    args = parsed.get("tool_args", {}) or {}
    intent = parsed.get("intent")

    logger.info("Decision parsed | intent=%s tool=%s args=%s", intent, tool, args)

    # --------------------------------------------------
    # SAFETY GUARDS
    # --------------------------------------------------
    if tool != "none" and "action" not in args:
        logger.warning("Tool selected without action")
        return {
            "response": "I need a clear action to proceed. Please rephrase your request."
        }

    logger.info("Routing to tool: %s", tool)

    return {
        "intent": intent,
        "tool_to_call": tool,
        "tool_args": args,
    }
