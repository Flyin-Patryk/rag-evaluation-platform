from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.sql import func

from rag_project.app.database import Base


class Documents(Base):
    __tablename__ = 'documents'

    id = Column(Integer, primary_key=True, index=True)

    filename = Column(String(255), nullable=False)
    pages_count = Column(Integer, nullable=True)

    status_load_pdf = Column(Boolean, default=False)
    time_load_pdf = Column(Float, nullable=True)
    error_load_pdf = Column(Text, nullable=True)

    status_prase_pdf = Column(Boolean, default=False)
    time_prase_pdf = Column(Float, nullable=True)
    error_prase_pdf = Column(Text, nullable=True)

    status_create_vector = Column(Boolean, default=False)
    time_create_vector = Column(Float, nullable=True)
    error_create_vector = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class Chat(Base):
    __tablename__ = 'chat'

    id = Column(Integer, primary_key=True, index=True)
    
    document_id = Column(
        Integer,
        ForeignKey('documents.id', ondelete='CASCADE'),
        nullable=False
    )
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=True)

    retrieved_context = Column(JSON, nullable=True)

    status_retrieve = Column(Boolean, default=False)
    time_retriever = Column(Float, nullable=True)
    error_retrieve = Column(Text, nullable=True)

    status_generate_answer = Column(Boolean, default=False)
    time_generate_answer = Column(Float, nullable=True)
    error_generate_answer = Column(Text, nullable=True)

    input_tokens = Column(Integer, nullable=True)
    output_tokens = Column(Integer, nullable=True)
    reasoning_tokens = Column(Integer, nullable=True)
    total_tokens = Column(Integer, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

class Evaluations(Base):
    __tablename__ = 'evaluations'

    id = Column(Integer, primary_key=True, index=True)

    chat_id = Column(
        Integer,
        ForeignKey("chat.id", ondelete="CASCADE"),
        nullable=False
    )

    faithfulness = Column(Float, nullable=True)
    context_relevance = Column(Float, nullable=True)
    answer_relevancy = Column(Float, nullable=True)

    status_evaluation = Column(Boolean, default=False)
    time_evaluate = Column(Float, nullable=True)
    error_evaluation = Column(Text, nullable=True)

    # time
    time_faithfulness = Column(Float, nullable=True)
    time_context_relevance =  Column(Float, nullable=True)
    time_answer_relevancy = Column(Float, nullable=True)

    faithfulness_input_tokens = Column(Integer, nullable=True)
    faithfulness_output_tokens = Column(Integer, nullable=True)
    faithfulness_reasoning_tokens = Column(Integer, nullable=True)
    faithfulness_total_tokens = Column(Integer, nullable=True)

    # Context Relevance
    context_relevance_input_tokens = Column(Integer, nullable=True)
    context_relevance_output_tokens = Column(Integer, nullable=True)
    context_relevance_reasoning_tokens = Column(Integer, nullable=True)
    context_relevance_total_tokens = Column(Integer, nullable=True)

    # Answer Relevancy
    answer_relevancy_input_tokens = Column(Integer, nullable=True)
    answer_relevancy_output_tokens = Column(Integer, nullable=True)
    answer_relevancy_reasoning_tokens = Column(Integer, nullable=True)
    answer_relevancy_total_tokens = Column(Integer, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )