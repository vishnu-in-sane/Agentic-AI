print("🔥 graph_app started")

from langgraph.graph import StateGraph
from typing import TypedDict

from agents.rag_agent import rag_agent
from agents.website_agent import website_agent


class GraphState(TypedDict):
    resume_context: str
    html: str


builder = StateGraph(GraphState)

builder.add_node("RAG_AGENT", rag_agent)
builder.add_node("WEBSITE_AGENT", website_agent)

builder.set_entry_point("RAG_AGENT")

builder.add_edge("RAG_AGENT", "WEBSITE_AGENT")

app = builder.compile()

print("🔥 invoking graph...")

result = app.invoke({})

print("✅ Static website generated via multi-agent RAG system")
