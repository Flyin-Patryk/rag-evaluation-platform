import asyncio  # noqa: N999
import tempfile
from pathlib import Path

import streamlit as st
from rag_project.app.database import SessionLocal
from rag_project.app.services import (
    chat_with_document,
    evaluate_answer,
    process_document,
)

# -----------------------------------------
# REST API
# -----------------------------------------

def upload_pdf(file):
    """Przetwarza PDF bezpośrednio przez service."""

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False
        ) as temp_file:
            temp_file.write(file.getvalue())
            temp_path = Path(temp_file.name)

        with SessionLocal() as db:
            document = process_document(temp_path, db)

        return document

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()



def ask_question(document_id: int, question: str):
    """Generuje odpowiedź bezpośrednio przez service."""

    with SessionLocal() as db:
        chat = chat_with_document(
            document_id=document_id,
            question=question,
            db=db
        )

        result = {
            "chat_id": chat.id,
            "document_id": chat.document_id,
            "question": chat.question,
            "answer": chat.answer,
            "status_retrieve": chat.status_retrieve,
            "status_generate_answer": chat.status_generate_answer,
        }

    return result


def run_evaluation(chat_id: int):
    """Uruchamia ewaluację bezpośrednio przez service."""

    with SessionLocal() as db:
        evaluation = asyncio.run(
            evaluate_answer(
                chat_id=chat_id,
                db=db
            )
        )

        return {
            "id": evaluation.id,
            "chat_id": evaluation.chat_id,
            "faithfulness": evaluation.faithfulness,
            "context_relevance": evaluation.context_relevance,
            "answer_relevancy": evaluation.answer_relevancy,
            "status_evaluation": evaluation.status_evaluation,
            "error_evaluation": evaluation.error_evaluation,
        }


# -----------------------------------------
# OBSŁUGA BŁĘDÓW API
# -----------------------------------------

def show_service_error(error):
    """Wyświetla błędy pochodzące z warstwy service."""

    if isinstance(error, ValueError):
        st.warning(str(error))

    elif isinstance(error, RuntimeError):
        st.error(str(error))

    else:
        st.error(f"An unexpected error occurred: {error}")


# -----------------------------------------
# STRONA CHAT
# -----------------------------------------


def chat():

    # -----------------------------------------
    # INITIAL SESSION STATE
    # -----------------------------------------

    defaults = {
        "document_id": None,
        "filename": None,
        "messages": [],
        "last_chat_id": None,
        "last_evaluation": None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    def reset_chat():
        st.session_state["messages"] = []
        st.session_state["last_chat_id"] = None
        st.session_state["last_evaluation"] = None


    def reset_document():
        reset_chat()
        st.session_state["document_id"] = None
        st.session_state["filename"] = None
        st.session_state["reset_uploader"] = True


    # -----------------------------------------
    # MODERN STYLING
    # -----------------------------------------

    st.markdown("""
    <style>
    .main-title {
        font-size: 32px;
        font-weight: 700;
        color: #EDE7F6;
        margin-bottom: 4px;
    }

    .main-subtitle {
        color: #A99BB9;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 19px;
        font-weight: 650;
        margin: 12px 0;
    }

    .document-card {
        background: linear-gradient(135deg, #30223F, #241B31);
        border: 1px solid #55416C;
        border-radius: 14px;
        padding: 18px;
        margin: 12px 0 20px 0;
    }

    .document-name {
        font-size: 15px;
        font-weight: 600;
        color: #F3ECFA;
    }

    .document-status {
        color: #69D6A2;
        font-size: 12px;
        margin-top: 6px;
    }

    .evaluation-heading {
        font-size: 21px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .evaluation-description {
        color: #A99BB9;
        font-size: 13px;
        margin-bottom: 15px;
    }

    .metric-card {
        background: #261E32;
        border: 1px solid #49385D;
        border-radius: 14px;
        padding: 16px;
        min-height: 120px;
    }

    .metric-name {
        font-size: 12px;
        color: #BBAEC9;
        margin-bottom: 12px;
    }

    .metric-value {
        font-size: 27px;
        font-weight: 750;
        color: #F5F0FA;
    }

    .metric-status {
        font-size: 12px;
        margin-top: 7px;
        color: #BBAEC9;
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #7650A0, #9669BD);
        border: none;
        border-radius: 9px;
        font-weight: 600;
    }

    div[data-testid="stForm"] {
        background: #211A2B;
        border: 1px solid #49385D;
        border-radius: 14px;
        padding: 15px;
    }

    </style>
    """, unsafe_allow_html=True)

    # -----------------------------------------
    # HEADER
    # -----------------------------------------

    st.markdown(
        '<div class="main-title">Research Assistant</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-subtitle">'
        'Explore your research documents with AI-powered assistance.'
        '</div>',
        unsafe_allow_html=True
    )

    # -----------------------------------------
    # DOCUMENT UPLOAD
    # -----------------------------------------

    st.markdown(
        '<div class="section-title">📄 Your research document</div>',
        unsafe_allow_html=True
    )

    if "uploader_key" not in st.session_state:
        st.session_state["uploader_key"] = 0

    if st.session_state.get("reset_uploader", False):
        st.session_state["uploader_key"] += 1
        st.session_state["reset_uploader"] = False

    uploaded_file = st.file_uploader(
        "Upload a PDF document",
        type=["pdf"],
        label_visibility="collapsed",
        key=f"uploaded_file_{st.session_state['uploader_key']}"
    )

    if uploaded_file is not None:

        st.caption(f"Selected file: {uploaded_file.name}")

        if st.button(
            "Process document",
            type="primary",
            use_container_width=True
        ):

            try:
                with st.spinner("Processing your document..."):

                    document = upload_pdf(uploaded_file)

                    st.session_state["document_id"] = document.id
                    st.session_state["filename"] = document.filename

                    st.session_state["messages"] = []
                    st.session_state["last_chat_id"] = None
                    st.session_state["last_evaluation"] = None

                st.rerun()

            except Exception as error:  # noqa: BLE001
                st.error(f"Document processing failed: {error}")


    # -----------------------------------------
    # ACTIVE DOCUMENT
    # -----------------------------------------

    document_id = st.session_state["document_id"]

    if document_id is not None:

        st.markdown(
            f"""
            <div class="document-card">
                <div class="document-name">
                    📑 {st.session_state["filename"]}
                </div>
                <div class="document-status">
                    ● Successfully processed
                </div>
                <div style="color:#A99BB9;font-size:12px;margin-top:8px;">
                    Document ID: {document_id}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        col1, col2 = st.columns(2)

        with col1:
            if st.button(
                "＋ New chat",
                use_container_width=True
            ):
                reset_chat()
                st.rerun()

        with col2:
            if st.button(
                "＋ New file",
                use_container_width=True
            ):
                reset_document()
                st.rerun()

        # -------------------------------------
        # CHAT HISTORY
        # -------------------------------------

        st.markdown(
            '<div class="section-title">💬 Conversation</div>',
            unsafe_allow_html=True
        )

        for message in st.session_state["messages"]:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # -------------------------------------
        # QUESTION INPUT
        # -------------------------------------

        with st.form("question_form", clear_on_submit=True):

            question = st.text_input(
                "Ask a question",
                placeholder="Ask anything about your document..."
            )

            submitted = st.form_submit_button(
                "Send message  ↑",
                type="primary",
                use_container_width=True
            )

        if submitted:

            if not question.strip():

                st.warning("Please enter a question.")

            else:

                try:
                    with st.spinner("Generating your answer..."):
                        result = ask_question(
                            document_id=document_id,
                            question=question.strip()
                        )

                    # Add user question
                    st.session_state["messages"].append({
                        "role": "user",
                        "content": question.strip()
                    })

                    # Add assistant answer
                    st.session_state["messages"].append({
                        "role": "assistant",
                        "content": result["answer"]
                    })

                    # Save chat ID
                    st.session_state["last_chat_id"] = result["chat_id"]

                    # Reset previous evaluation
                    st.session_state["last_evaluation"] = None

                    st.rerun()

                except Exception as error:  # noqa: BLE001
                    show_service_error(error)

        # -------------------------------------
        # EVALUATION
        # -------------------------------------

        chat_id = st.session_state["last_chat_id"]

        if chat_id is not None:

            st.divider()

            st.markdown(
                '<div class="section-title">📊 Answer quality</div>',
                unsafe_allow_html=True
            )

            if st.button(
                "Evaluate answer",
                type="primary",
                use_container_width=True
            ):

                try:
                    with st.spinner("Evaluating answer quality..."):

                        evaluation = run_evaluation(chat_id)

                    st.session_state["last_evaluation"] = evaluation

                except Exception as error:  # noqa: BLE001
                    show_service_error(error)

            # ---------------------------------
            # DISPLAY EVALUATION AS METRICS
            # ---------------------------------

            evaluation = st.session_state["last_evaluation"]

            if evaluation is not None:

                if evaluation.get("status_evaluation"):

                    st.success("Evaluation completed successfully.")

                    st.markdown(
                        '<div class="evaluation-heading">'
                        'Evaluation results'
                        '</div>'
                        '<div class="evaluation-description">'
                        'Quality metrics for the generated answer'
                        '</div>',
                        unsafe_allow_html=True
                    )

                    metrics = [
                        ("Faithfulness", "faithfulness"),
                        ("Context Relevance", "context_relevance"),
                        ("Answer Relevancy", "answer_relevancy"),
                    ]

                    columns = st.columns(3)

                    for column, (label, key) in zip(columns, metrics):

                        value = evaluation.get(key)

                        with column:

                            if value is not None:

                                score = max(0.0, min(1.0, float(value)))

                                if score >= 0.8:
                                    status = "Excellent"
                                elif score >= 0.6:
                                    status = "Good"
                                elif score >= 0.4:
                                    status = "Moderate"
                                else:
                                    status = "Low"

                                st.markdown(
                                    f"""
                                    <div class="metric-card">
                                        <div class="metric-name">{label}</div>
                                        <div class="metric-value">
                                            {score:.1%}
                                        </div>
                                        <div class="metric-status">
                                            {status}
                                        </div>
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )

                                st.progress(score)

                            else:
                                st.warning(f"{label}: unavailable")

                    st.caption(
                        f"Evaluation ID: {evaluation.get('id', 'N/A')} "
                        f"· Chat ID: {evaluation.get('chat_id', chat_id)}"
                    )

                else:

                    st.error("Evaluation could not be completed.")

                    if evaluation.get("error_evaluation"):
                        st.write(evaluation["error_evaluation"])
