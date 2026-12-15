
from langgraph.graph import StateGraph, START, END

from agents.state import AgentState
from agents.router import classify_question
from agents.document_agent import document_agent
from agents.sql_agent import sql_agent
from agents.mongodb_agent import mongodb_agent
from agents.general_agent import general_agent
from agents.verifier import verify_answer


def router_node(state):
    print("\n[ROUTER] Classifying question...")

    route = classify_question(state["question"])

    print(f"[ROUTER] Selected agent: {route.upper()}")

    return {
        "route": route
    }


def route_question(state):
    return state["route"]


workflow = StateGraph(AgentState)

# Register nodes
workflow.add_node("router", router_node)
workflow.add_node("document_agent", document_agent)
workflow.add_node("sql_agent", sql_agent)
workflow.add_node("mongodb_agent", mongodb_agent)
workflow.add_node("general_agent", general_agent)
workflow.add_node("verifier", verify_answer)

# Start with router
workflow.add_edge(START, "router")

# Route to the correct specialized agent
workflow.add_conditional_edges(
    "router",
    route_question,
    {
        "document": "document_agent",
        "sql": "sql_agent",
        "mongodb": "mongodb_agent",
        "general": "general_agent"
    }
)

# Verify document answers
workflow.add_edge("document_agent", "verifier")

# Finish after verification or other agents
workflow.add_edge("verifier", END)
workflow.add_edge("sql_agent", END)
workflow.add_edge("mongodb_agent", END)
workflow.add_edge("general_agent", END)

# Compile graph
agentic_rag = workflow.compile()
