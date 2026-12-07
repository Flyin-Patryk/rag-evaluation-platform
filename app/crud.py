from sqlalchemy.orm import Session

from rag_project.app.models import Chat, Documents, Evaluations


def create_documents(
    db: Session,
    filename: str,
    pages_count: int,
    status_load_pdf: bool,
    time_load_pdf: float | None,
    error_load_pdf: str | None,
    status_prase_pdf: bool,
    time_prase_pdf: float | None,
    error_prase_pdf: str | None,
    status_create_vector: bool,
    time_create_vector: float | None,
    error_create_vector: str | None,
):
    document = Documents(
        filename=filename,
        pages_count=pages_count,
        status_load_pdf=status_load_pdf,
        time_load_pdf=time_load_pdf,
        error_load_pdf=error_load_pdf,
        status_prase_pdf=status_prase_pdf,
        time_prase_pdf=time_prase_pdf,
        error_prase_pdf=error_prase_pdf,
        status_create_vector=status_create_vector,
        time_create_vector=time_create_vector,
        error_create_vector=error_create_vector
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    return document

def get_document(db: Session, document_id: int):
    return db.query(Documents).filter(Documents.id==document_id).first()


def create_chat(
    db: Session,
    document_id: int,
    question: str,
    answer: str | None,
    retrieved_context: list[str] | None,
    status_retrieve: bool,
    time_retriever: float | None,
    error_retrieve: str | None,
    status_generate_answer: bool,
    time_generate_answer: float | None,
    error_generate_answer: str | None,
    input_tokens: int | None,
    output_tokens: int | None,
    reasoning_tokens: int | None,
    total_tokens: int | None,
):
    chat = Chat(
        document_id=document_id,
        question=question,
        answer=answer,
        retrieved_context=retrieved_context,
        status_retrieve=status_retrieve,
        time_retriever=time_retriever,
        error_retrieve=error_retrieve,
        status_generate_answer=status_generate_answer,
        time_generate_answer=time_generate_answer,
        error_generate_answer=error_generate_answer,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        reasoning_tokens=reasoning_tokens,
        total_tokens=total_tokens
    )

    db.add(chat)
    db.commit()
    db.refresh(chat)

    return chat

def get_chat(db: Session, chat_id: int):
    return db.query(Chat).filter(
        Chat.id == chat_id
    ).first()


def create_evaluation(
    db: Session,
    chat_id: int,
    faithfulness: float | None,
    context_relevance: float | None,
    answer_relevancy: float | None,
    status_evaluation: bool,
    time_evaluate: float | None,
    time_faithfulness: float | None,
    time_context_relevance: float | None,
    time_answer_relevancy: float | None,
    error_evaluation: str | None,

    faithfulness_input_tokens: int | None,
    faithfulness_output_tokens: int | None,
    faithfulness_reasoning_tokens: int | None,
    faithfulness_total_tokens: int | None,

    context_relevance_input_tokens: int | None,
    context_relevance_output_tokens: int | None,
    context_relevance_reasoning_tokens: int | None,
    context_relevance_total_tokens: int | None,

    answer_relevancy_input_tokens: int | None,
    answer_relevancy_output_tokens: int | None,
    answer_relevancy_reasoning_tokens: int | None,
    answer_relevancy_total_tokens: int | None,
):
    evaluation = Evaluations(
        chat_id=chat_id,
        faithfulness=faithfulness,
        context_relevance=context_relevance,
        answer_relevancy=answer_relevancy,
        status_evaluation=status_evaluation,
        time_evaluate=time_evaluate,
        time_faithfulness=time_faithfulness,
        time_context_relevance=time_context_relevance,
        time_answer_relevancy=time_answer_relevancy,
        error_evaluation=error_evaluation,

        faithfulness_input_tokens=faithfulness_input_tokens,
        faithfulness_output_tokens=faithfulness_output_tokens,
        faithfulness_reasoning_tokens=faithfulness_reasoning_tokens,
        faithfulness_total_tokens=faithfulness_total_tokens,

        context_relevance_input_tokens=context_relevance_input_tokens,
        context_relevance_output_tokens=context_relevance_output_tokens,
        context_relevance_reasoning_tokens=context_relevance_reasoning_tokens,
        context_relevance_total_tokens=context_relevance_total_tokens,

        answer_relevancy_input_tokens=answer_relevancy_input_tokens,
        answer_relevancy_output_tokens=answer_relevancy_output_tokens,
        answer_relevancy_reasoning_tokens=answer_relevancy_reasoning_tokens,
        answer_relevancy_total_tokens=answer_relevancy_total_tokens,
    )

    db.add(evaluation)
    db.commit()
    db.refresh(evaluation)  

    return evaluation


def get_evaluations(db: Session, chat_id: int):
    return db.query(Evaluations).filter(
        Evaluations.chat_id == chat_id
    ).all()