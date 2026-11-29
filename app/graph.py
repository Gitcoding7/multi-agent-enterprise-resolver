import os
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt
from langchain_openai import ChatOpenAI
from app.state import AgentState, RouteDecision
from app.tools import create_support_action_ticket
from app.rag import retrieve_sops

llm = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0)
checkpointer = MemorySaver()


def router_node(state: AgentState) -> dict:
    structured_llm = llm.with_structured_output(RouteDecision)
    decision: RouteDecision = structured_llm.invoke(
        f"Classify this enterprise support query:\n{state['query']}"
    )
    return {
        "route": decision.route,
        "risk_level": decision.risk_level,
    }


def researcher_node(state: AgentState) -> dict:
    docs = retrieve_sops(state["query"])
    return {"context": docs}


def action_node(state: AgentState) -> dict:
    if state.get("risk_level") == "high" and state.get("approval_status") != "approved":
        human_decision = interrupt({
            "message": "High-risk action requires human approval before execution.",
            "ticket_id": state["ticket_id"],
            "query": state["query"],
        })
        if human_decision.get("approved") is not True:
            return {
                "approval_status": "rejected",
                "final_response": "Action was not approved. Escalated to human ops queue.",
            }

    result = create_support_action_ticket.invoke({
        "system_name": "EnterprisePortal",
        "action_type": "automated_resolution",
        "details": state["query"],
    })
    return {
        "approval_status": "approved",
        "tool_result": result,
    }


def responder_node(state: AgentState) -> dict:
    if state.get("final_response"):
        return {"final_response": state["final_response"]}

    prompt = (
        f"Query: {state['query']}\n"
        f"Context: {state.get('context', [])}\n"
        f"Tool Result: {state.get('tool_result', 'N/A')}\n"
        "Provide a concise, clear resolution summary."
    )
    reply = llm.invoke(prompt)
    return {"final_response": reply.content}


def route_after_router(state: AgentState) -> str:
    if state.get("route") == "execute_action":
        return "action"
    return "researcher"


builder = StateGraph(AgentState)
builder.add_node("router", router_node)
builder.add_node("researcher", researcher_node)
builder.add_node("action", action_node)
builder.add_node("responder", responder_node)

builder.add_edge(START, "router")
builder.add_conditional_edges("router", route_after_router, {
    "researcher": "researcher",
    "action": "action",
})
builder.add_edge("researcher", "responder")
builder.add_edge("action", "responder")
builder.add_edge("responder", END)

graph = builder.compile(checkpointer=checkpointer)
