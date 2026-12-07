
import time
from pathlib import Path

from sqlalchemy.orm import Session

from rag_project.app.crud import (
    create_chat,
    create_documents,
    create_evaluation,
    get_chat,
    get_document,
)
from rag_project.app.graphs.chat_graph import chat_graph
from rag_project.app.graphs.document_graph import document_graph
from rag_project.app.graphs.evaluation_graph import evaluation_graph

vector_stores = {}


def process_document(pdf_path: Path, db: Session):

    initial_state = {
        "pdf_path": pdf_path
    }

    result = document_graph.invoke(initial_state)

    if not result.get("status_create_vector_store"):
        raise RuntimeError(
            result.get("error_create_vector_store")
            or "Failed to create vector store."
        )

    vector_store = result.get("vector_store")

    if vector_store is None:
        raise RuntimeError("Vector store is empty.")

    document = create_documents(
        db=db,
        filename=pdf_path.name,
        pages_count=len(result.get("pages", [])),
        status_load_pdf=result.get("status_load_pdf", False),
        time_load_pdf=result.get("time_load_pdf"),
        error_load_pdf=result.get("error_pdf_loader"),
        status_prase_pdf=result.get("status_prase_pdf", False),
        time_prase_pdf=result.get("time_prase_pdf"),
        error_prase_pdf=result.get("error_prase_pdf"),
        status_create_vector=True,
        time_create_vector=result.get("time_create_vector"),
        error_create_vector=None
    )

    # Zapis vector store pod ID dokumentu
    vector_stores[document.id] = vector_store

    print("DOCUMENT SAVED:", document.id)
    print("VECTOR STORE SAVED:", document.id)
    print("AVAILABLE VECTOR STORES:", list(vector_stores.keys()))

    return document


def chat_with_document(
    document_id: int,
    question: str,
    db: Session
):

    document = get_document(db, document_id)

    if document is None:
        raise ValueError("Document not found.")

    vector_store = vector_stores.get(document_id)

    if vector_store is None:
        raise ValueError(
            "Vector store not found in memory. "
            "Please process the PDF again."
        )

    initial_state = {
        "question": question,
        "vector_store": vector_store
    }

    result = chat_graph.invoke(initial_state)

    if not result.get("status_generate_answer"):
        raise RuntimeError(
            result.get("error_generate_answer")
            or "Failed to generate answer."
        )

    chat = create_chat(
        db=db,
        document_id=document_id,
        question=question,
        answer=result["answer"].answer,
        retrieved_context=[
            doc.page_content
            for doc in result.get("retrieved_docs", [])
        ],
        status_retrieve=result.get("status_retrieve", False),
        time_retriever=result.get("time_retriever"),
        error_retrieve=result.get("error_retrieve"),
        status_generate_answer=result.get(
            "status_generate_answer", False
        ),
        time_generate_answer=result.get("time_generate_answer"),
        error_generate_answer=result.get("error_generate_answer"),
        input_tokens=result.get("input_tokens"),
        output_tokens=result.get("output_tokens"),
        reasoning_tokens=result.get("reasoning_tokens"),
        total_tokens=result.get("total_tokens")
    )

    return chat


async def evaluate_answer(chat_id: int, db: Session):

    chat = get_chat(db, chat_id)

    if chat is None:
        raise ValueError("Chat not found.")

    initial_state = {
        "question": chat.question,
        "answer": chat.answer,
        "context": chat.retrieved_context
    }

    start_time = time.perf_counter()

    try:
        result = await evaluation_graph.ainvoke(initial_state)
    finally:
        time_evaluate = round(
            time.perf_counter() - start_time, 5
        )

    evaluation = create_evaluation(
        db=db,
        chat_id=chat.id,

        faithfulness=result.get("faithfulness"),
        context_relevance=result.get("context_relevance"),
        answer_relevancy=result.get("answer_relevancy"),

        status_evaluation=result.get("status_evaluation", False),
        time_evaluate=time_evaluate,
        error_evaluation=result.get("error_evaluation"),

        time_faithfulness=result.get("time_faithfulness"),
        time_context_relevance=result.get("time_context_relevance"),
        time_answer_relevancy=result.get("time_answer_relevancy"),

        faithfulness_input_tokens=result.get("faithfulness_input_tokens"),
        faithfulness_output_tokens=result.get("faithfulness_output_tokens"),
        faithfulness_reasoning_tokens=result.get("faithfulness_reasoning_tokens"),
        faithfulness_total_tokens=result.get("faithfulness_total_tokens"),

        context_relevance_input_tokens=result.get("context_relevance_input_tokens"),
        context_relevance_output_tokens=result.get("context_relevance_output_tokens"),
        context_relevance_reasoning_tokens=result.get("context_relevance_reasoning_tokens"),
        context_relevance_total_tokens=result.get("context_relevance_total_tokens"),

        answer_relevancy_input_tokens=result.get("answer_relevancy_input_tokens"),
        answer_relevancy_output_tokens=result.get("answer_relevancy_output_tokens"),
        answer_relevancy_reasoning_tokens=result.get("answer_relevancy_reasoning_tokens"),
        answer_relevancy_total_tokens=result.get("answer_relevancy_total_tokens"),
    )

    return evaluation
