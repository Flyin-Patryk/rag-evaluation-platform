from langgraph.graph import END, START, StateGraph

from rag_project.app.graphs.graph_conditions_function import status_retrieve
from rag_project.app.nodes.chat_rag import generate_answer, get_retriever
from rag_project.app.schemas import ChatState

chat_builder = StateGraph(ChatState)

# Nodes
chat_builder.add_node("get_retriever", get_retriever)
chat_builder.add_node("generate_answer", generate_answer)

# Edges
chat_builder.add_edge(START, "get_retriever")

chat_builder.add_conditional_edges(
    "get_retriever",
    status_retrieve,
    {
        "success": "generate_answer",
        "failed": END
    }
)

chat_builder.add_edge("generate_answer", END)

chat_graph = chat_builder.compile()