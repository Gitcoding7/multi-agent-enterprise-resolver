from fastapi import FastAPI
from pydantic import BaseModel
from langgraph.types import Command
from app.graph import graph

app = FastAPI(
    title="Autonomous Multi-Agent Enterprise Resolution System",
    description="Stateful LangGraph multi-agent workflow with RAG, tool calling, and Human-in-the-Loop guardrails.",
    version="1.0.0",
)


class TicketRequest(BaseModel):
    ticket_id: str
    query: str


class ApprovalRequest(BaseModel):
    ticket_id: str
    approved: bool


@app.post("/resolve")
def resolve_ticket(request: TicketRequest):
    config = {"configurable": {"thread_id": request.ticket_id}}
    result = graph.invoke(
        {"ticket_id": request.ticket_id, "query": request.query},
        config=config,
    )
    if "__interrupt__" in result:
        return {
            "status": "pending_approval",
            "ticket_id": request.ticket_id,
            "interrupt": result["__interrupt__"],
        }
    return {
        "status": "completed",
        "ticket_id": request.ticket_id,
        "route": result.get("route"),
        "final_response": result.get("final_response"),
    }


@app.post("/approve")
def approve_action(request: ApprovalRequest):
    config = {"configurable": {"thread_id": request.ticket_id}}
    result = graph.invoke(
        Command(resume={"approved": request.approved}),
        config=config,
    )
    return {
        "status": "completed",
        "ticket_id": request.ticket_id,
        "approval_status": result.get("approval_status"),
        "final_response": result.get("final_response"),
    }
