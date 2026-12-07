from langgraph.graph import END, START, StateGraph

from rag_project.app.graphs.graph_conditions_function import (
    status_load_pdf,
    status_parsed_pdf,
    status_vector_store,
)
from rag_project.app.nodes.documents import create_vector_store, load_pdf, praser_pdf
from rag_project.app.schemas import DocumentState

builder = StateGraph(DocumentState)

# Nodes
builder.add_node("load_pdf", load_pdf)
builder.add_node("praser_pdf", praser_pdf)
builder.add_node("create_vector_store", create_vector_store)

# Edges
builder.add_edge(START, "load_pdf")

builder.add_conditional_edges(
    "load_pdf",
    status_load_pdf,
    {
        "success": "praser_pdf",
        "failed": END
    }
)

builder.add_conditional_edges(
    "praser_pdf",
    status_parsed_pdf,
    {
        "success": "create_vector_store",
        "failed": END
    }
)

builder.add_conditional_edges(
    "create_vector_store",
    status_vector_store,
    {
        "success": END,
        "failed": END
    }
)

# Compile
document_graph = builder.compile()
