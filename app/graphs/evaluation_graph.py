from langgraph.graph import END, START, StateGraph

from rag_project.app.nodes.evaluation import (
    evaluate_answer_relevance,
    evaluate_context_relevance,
    evaluate_faithfulness,
    mark_evaluation_success,
)
from rag_project.app.schemas import EvaluationState

evaluation_builder = StateGraph(EvaluationState)

evaluation_builder.add_node('evaluate_faithfulness', evaluate_faithfulness)
evaluation_builder.add_node('evaluate_answer_relevance', evaluate_answer_relevance)
evaluation_builder.add_node('evaluate_context_relevance', evaluate_context_relevance)
evaluation_builder.add_node('mark_evaluation_success', mark_evaluation_success)

evaluation_builder.add_edge(START, 'evaluate_faithfulness')
evaluation_builder.add_edge('evaluate_faithfulness', 'evaluate_answer_relevance')
evaluation_builder.add_edge('evaluate_answer_relevance', 'evaluate_context_relevance')
evaluation_builder.add_edge('evaluate_context_relevance', 'mark_evaluation_success')
evaluation_builder.add_edge('mark_evaluation_success', END)

evaluation_graph = evaluation_builder.compile()