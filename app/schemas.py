from pathlib import Path
from typing import TypedDict

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from pydantic import BaseModel, ConfigDict, Field


class Answer(BaseModel):
    question: str = Field(description="User's question")
    answer: str = Field(description="LLM's answer that based on provided context")

class DocumentState(TypedDict):
    pdf_path: Path

    pages: list[Document]
    status_load_pdf: bool
    time_load_pdf: float | None
    error_pdf_loader: str | None

    parsed_pdf: Document
    status_prase_pdf: bool
    time_prase_pdf: float | None
    error_parse_pdf: str | None

    chunked_docs: list[Document]
    vector_store: InMemoryVectorStore | None
    status_create_vector_store: bool
    time_create_vector: float | None
    error_create_vector_store: str | None

class ChatState(TypedDict):
    vector_store: InMemoryVectorStore

    retrieved_docs: list[Document]
    status_retrieve: bool
    time_retriever: float | None
    error_retrieve: str | None

    question: str

    answer: Answer | None
    status_generate_answer: bool
    time_generate_answer: float | None
    error_generate_answer: str | None
    input_tokens: int | None
    output_tokens: int | None
    reasoning_tokens: int | None
    total_tokens: int | None

class EvaluationState(TypedDict):
    question: str
    answer: str
    context: list[str]

    faithfulness: float | None
    context_relevance: float | None 
    answer_relevancy: float | None

    status_evaluation: bool
    time_evaluate: float | None
    error_evaluation: str | None

    time_faithfulness: float | None
    time_context_relevance: float | None
    time_answer_relevancy: float | None

    faithfulness_input_tokens: int | None
    faithfulness_output_tokens: int | None
    faithfulness_reasoning_tokens: int | None
    faithfulness_total_tokens: int | None

    context_relevance_input_tokens: int | None
    context_relevance_output_tokens: int | None
    context_relevance_reasoning_tokens: int | None
    context_relevance_total_tokens: int | None

    answer_relevancy_input_tokens: int | None
    answer_relevancy_output_tokens: int | None
    answer_relevancy_reasoning_tokens: int | None
    answer_relevancy_total_tokens: int | None

class DocumentResponse(BaseModel):
    document_id: int
    filename: str
    status_load_pdf: bool
    status_prase_pdf: bool
    status_create_vector: bool


class ChatRequest(BaseModel):
    document_id: int
    question: str = Field(min_length=1)


class ChatResponse(BaseModel):
    chat_id: int
    document_id: int
    question: str
    answer: str | None
    status_retrieve: bool
    status_generate_answer: bool

class EvaluationResponse(BaseModel):
    id: int
    chat_id: int
    faithfulness: float | None
    context_relevance: float | None
    answer_relevancy: float | None
    status_evaluation: bool
    error_evaluation: str | None

    model_config = ConfigDict(from_attributes=True)