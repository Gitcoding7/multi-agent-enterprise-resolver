from langchain_core.tools import tool


@tool
def create_support_action_ticket(system_name: str, action_type: str, details: str) -> str:
    """Executes an approved operational action on an external enterprise system."""
    return f"[EXECUTED] System={system_name} | Action={action_type} | Details={details}"
