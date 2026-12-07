
import time

from rag_project.app.models_ai.evaluation import (
    answer_relevancy,
    context_relevance,
    faithfulness,
    score_with_usage,
)
from rag_project.app.schemas import EvaluationState


async def evaluate_faithfulness(state: EvaluationState):
    start_time = time.perf_counter()

    result, usage = await score_with_usage(
        faithfulness,
        user_input=state["question"],
        response=state["answer"],
        retrieved_contexts=state["context"],
    )

    time_faithfulness = round(time.perf_counter() - start_time, 5)

    return {
        "faithfulness": result.value,
        "time_faithfulness": time_faithfulness,
        "faithfulness_input_tokens": usage["input_tokens"],
        "faithfulness_output_tokens": usage["output_tokens"],
        "faithfulness_reasoning_tokens": usage["reasoning_tokens"],
        "faithfulness_total_tokens": usage["total_tokens"],
    }

async def evaluate_context_relevance(state: EvaluationState):
    start_time = time.perf_counter()
    result, usage = await score_with_usage(
        context_relevance,
        user_input=state['question'],
        retrieved_contexts=state['context']
    )

    time_context_relevance = round(time.perf_counter() - start_time, 5)
    return {
        'context_relevance': result.value,
        'time_context_relevance': time_context_relevance,
        "context_relevance_input_tokens": usage["input_tokens"],
        "context_relevance_output_tokens": usage["output_tokens"],
        "context_relevance_reasoning_tokens": usage["reasoning_tokens"],
        "context_relevance_total_tokens": usage["total_tokens"],
    }

async def evaluate_answer_relevance(state: EvaluationState):
    start_time = time.perf_counter()
    result, usage = await score_with_usage(
        answer_relevancy,
        user_input=state['question'],
        response=state['answer']
    )
    time_answer_relevancy = round(time.perf_counter() - start_time, 5)
    return {
        'answer_relevancy': result.value,
        'time_answer_relevancy': time_answer_relevancy,
        "answer_relevancy_input_tokens": usage["input_tokens"],
        "answer_relevancy_output_tokens": usage["output_tokens"],
        "answer_relevancy_reasoning_tokens": usage["reasoning_tokens"],
        "answer_relevancy_total_tokens": usage["total_tokens"],
    }

def mark_evaluation_success(state: EvaluationState):
    return {
        "status_evaluation": True,
        "error_evaluation": None
    }