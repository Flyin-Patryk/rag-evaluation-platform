import os
from contextvars import ContextVar

from openai import AsyncOpenAI
from ragas.embeddings import embedding_factory
from ragas.llms import llm_factory
from ragas.metrics.collections import (
    AnswerRelevancy,
    ContextRecall,
    ContextRelevance,
    Faithfulness,
)

from rag_project.app.config import EvaluationConfig

GROQ_API_KEY = os.getenv('GROQ_API_KEY')

client = AsyncOpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
)
evaluator_llm = llm_factory(
    model=EvaluationConfig.LLM_MODEL,
    provider=EvaluationConfig.PROVIDER,
    client=client,
    max_tokens=EvaluationConfig.MAX_TOKENS,
    reasoning_effort=EvaluationConfig.REASONING_EFFORT,
)

current_usage = ContextVar("current_usage", default=None)

original_agenerate = evaluator_llm.agenerate


async def tracked_agenerate(prompt, response_model):
    response = await original_agenerate(prompt, response_model)

    usage_data = current_usage.get()

    if usage_data is not None:
        raw_response = getattr(response, "_raw_response", None)
        usage = getattr(raw_response, "usage", None)

        if usage is not None:
            values = {
                "input_tokens": getattr(usage, "prompt_tokens", None),
                "output_tokens": getattr(usage, "completion_tokens", None),
                "total_tokens": getattr(usage, "total_tokens", None),
                "reasoning_tokens": getattr(
                    getattr(usage, "completion_tokens_details", None),
                    "reasoning_tokens",
                    None,
                ),
            }

            for key, value in values.items():
                if value is not None:
                    usage_data[key] = (usage_data[key] or 0) + value

    return response


evaluator_llm.agenerate = tracked_agenerate

evaluator_embed = embedding_factory(
    "huggingface",
    model=EvaluationConfig.EMBEDDING_MODEL,
    interface="modern",
)

faithfulness = Faithfulness(llm=evaluator_llm)
context_recall = ContextRecall(llm=evaluator_llm)
context_relevance = ContextRelevance(llm=evaluator_llm)
answer_relevancy = AnswerRelevancy(
    llm=evaluator_llm,
    embeddings=evaluator_embed,
    strictness=1,
)

async def score_with_usage(metric, **kwargs):
    usage = {
        "input_tokens": None,
        "output_tokens": None,
        "reasoning_tokens": None,
        "total_tokens": None,
    }

    token = current_usage.set(usage)

    try:
        result = await metric.ascore(**kwargs)
    finally:
        current_usage.reset(token)

    return result, usage

class TokenUsage:
    def __init__(self):
        self.input_tokens = 0
        self.output_tokens = 0
        self.reasoning_tokens = 0
        self.total_tokens = 0