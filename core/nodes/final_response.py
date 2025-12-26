from langchain_core.messages import HumanMessage
from core.llm.azure_llm import llm
from core.graph.state import AssistantState

def final_response_node(state: AssistantState):
    prompt = f"""
User request:
{state['user_input']}

Tool output:
{state.get('tool_result')}

Respond as a helpful assistant.
"""

    response = llm.invoke([HumanMessage(content=prompt)])

    return {"response": response.content}
