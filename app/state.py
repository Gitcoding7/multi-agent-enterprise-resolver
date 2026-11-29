from typing import Literal, Optional, List
from typing_extensions import TypedDict
from pydantic import BaseModel, Field


class RouteDecision(BaseModel):
    route: Literal["research_only", "execute_action"] = Field(
        description="Choose research_only for policy/info queries, execute_action when a tool action is needed."
    )
    reason: str = Field(description="Short reason for the routing decision.")
    risk_level: Literal["low", "high"] = Field(
        default="low",
        description="Mark high if the requested action modifies external state or permissions."
    )


class AgentState(TypedDict):
    ticket_id: str
    query: str
    route: Optional[str]
    risk_level: Optional[str]
    context: List[str]
    tool_result: Optional[str]
    approval_status: Optional[str]
    final_response: Optional[str]
