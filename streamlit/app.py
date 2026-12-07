
import sys
from pathlib import Path

PROJECT_PARENT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_PARENT))


import streamlit as st
from rag_project.streamlit.Chat import chat
from rag_project.streamlit.Statistic import (
    chat_statistics,
    documents_statistics,
    evaluation_statistics,
)
from rag_project.streamlit.Usage import chat_usage, evaluation_usage

st.set_page_config(
    page_title="RAG Evaluation Platform",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom styling
st.markdown(
    """
    <style>
    /* Sidebar background */
    [data-testid="stSidebar"] {
        background-color: #21152F;
    }

    [data-testid="stSidebar"] * {
        color: #F3ECFA;
    }

    /* Sidebar header */
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        text-align: center;
    }

    /* Navigation container */
    [data-testid="stSidebar"] [data-testid="stRadio"] {
        width: 100%;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] > div {
        width: 100%;
        gap: 12px;
    }

    /* Equal navigation tiles */
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        box-sizing: border-box;
        width: 100%;
        min-width: 100%;
        height: 54px;
        min-height: 54px;
        display: flex;
        align-items: center;
        justify-content: flex-start;
        background-color: #2D203B;
        border: 1px solid #443253;
        border-radius: 10px;
        padding: 0 18px;
        font-size: 17px;
        font-weight: 500;
        margin: 0;
    }

    /* Hover */
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background-color: #382748;
    }

    /* Selected tile */
    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        background-color: #68418A;
        border-color: #8A62AD;
    }

    /* Hide radio circles */
    [data-testid="stSidebar"] [data-testid="stRadio"] input {
        display: none;
    }
    /* Inactive buttons */
    [data-testid="stSidebar"] [data-testid="stButton"] button[kind="secondary"] {
        background-color: #000000;
        color: #FFFFFF;
    }

    </style>
    
    """,
    unsafe_allow_html=True
)


# Page functions
def overview():

    # -----------------------------------------
    # HEADER
    # -----------------------------------------

    st.title("Welcome to RAG Evaluation Platform")

    st.write(
        """
        Explore scientific publications with the power of
        **Retrieval-Augmented Generation (RAG)**.

        This platform allows you to upload scientific articles in PDF format,
        ask questions about their content, and evaluate the quality of
        AI-generated answers.
        """
    )

    st.divider()

    # -----------------------------------------
    # HOW IT WORKS
    # -----------------------------------------

    st.subheader("How it works")

    st.markdown(
        """
        1. **Upload a scientific article** – provide a PDF document.
        2. **Ask questions** – interact with the textual content of your publication.
        3. **Retrieve relevant information** – the RAG pipeline searches for relevant text passages.
        4. **Generate answers** – receive context-based answers using retrieved passages.
        5. **Evaluate performance** – assess answer quality using RAGAS evaluation metrics.
        """
    )

    st.divider()

    # -----------------------------------------
    # DOCUMENT PROCESSING
    # -----------------------------------------

    st.subheader("Document processing")

    st.write(
        """
        The platform is designed for processing scientific publications
        and focuses on their main textual content.
        """
    )

    st.markdown(
        """
        The PDF processing pipeline is designed to exclude or filter:

        - Abstract and preliminary content before the detected Introduction section
        - References and bibliography
        - Numeric in-text reference markers
        - Recognized figure and table captions
        - Selected publisher-related text and metadata

        Figures, images, charts and other graphical elements are not
        interpreted visually. The platform works with extracted text only.

        Only the processed text is used for information retrieval
        and question answering.
        """
    )

    st.divider()

    # -----------------------------------------
    # DATA HANDLING
    # -----------------------------------------

    st.subheader("Data handling and privacy")

    st.markdown(
        """
        - **No permanent PDF storage:** uploaded PDF files are temporarily
          stored during processing and are not retained in the application's
          `uploads` directory.
        - **Document metadata:** the database stores document information,
          including the filename and number of pages, together with processing
          statuses and timestamps.
        - **In-memory vector store:** document embeddings are kept in memory
          rather than saved in a persistent vector database.
        - **Temporary processing:** extracted text and document vectors are
          used by the RAG pipeline to answer questions.
        """
    )

    st.divider()

    # -----------------------------------------
    # EVALUATION
    # -----------------------------------------

    st.subheader("RAG evaluation")

    st.write(
        """
        The platform uses RAGAS-inspired metrics to evaluate the quality
        of generated answers and the retrieval process.
        """
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### Faithfulness")
        st.write(
            "Measures whether the generated answer is supported by the retrieved context."
        )

    with col2:
        st.markdown("### Context Relevance")
        st.write(
            "Assesses how relevant the retrieved information is to the question."
        )

    with col3:
        st.markdown("### Answer Relevancy")
        st.write(
            "Evaluates how well the generated answer addresses the user's question."
        )

    st.divider()

    # -----------------------------------------
    # PLATFORM SECTIONS
    # -----------------------------------------

    st.subheader("Platform sections")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📊 Statistics")
        st.write(
            "Explore platform activity, document processing information "
            "and RAG evaluation results."
        )

    with col2:
        st.markdown("### 📈 Usage")
        st.write(
            "Monitor token consumption and estimated language model costs."
        )

    with col3:
        st.markdown("### 💬 Chat")
        st.write(
            "Upload scientific publications, ask questions and evaluate "
            "AI-generated answers."
        )


def statistics():
    st.title("Statistics")

    if "statistics_page" not in st.session_state:
        st.session_state.statistics_page = "Documents"

    stat_page = st.session_state.statistics_page

    if stat_page == "Documents":
        documents_statistics()

    elif stat_page == "Chat":
        chat_statistics()

    elif stat_page == "Evaluation":
        evaluation_statistics()


def usage():
    st.title("Usage")

    if "usage_page" not in st.session_state:
        st.session_state.usage_page = "Chat"

    usage_page = st.session_state.usage_page

    if usage_page == "Chat":
        chat_usage()

    elif usage_page == "Evaluation":
        evaluation_usage()


# def chat():
#     st.title("Research Chat")
#     st.write("Document upload and chat interface will be displayed here.")


with st.sidebar:

    st.markdown(
        """
        <div style="text-align:center; padding-top:25px;">
            <div style="font-size:48px;">📄🔍</div>
            <h2 style="margin-bottom:0;">Research Assistant</h2>
            <p style="color:#B9A8C9; font-size:13px;">
                RAG Evaluation Platform
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<div style='height:60px;'></div>", unsafe_allow_html=True)

    if "selected_page" not in st.session_state:
        st.session_state.selected_page = "Overview"

    if "statistics_page" not in st.session_state:
        st.session_state.statistics_page = "Documents"

    if "usage_page" not in st.session_state:
        st.session_state.usage_page = "Chat"

    # =====================================
    # MAIN NAVIGATION
    # =====================================

    # Overview
    if st.button(
        "🏠  Overview",
        key="nav_Overview",
        use_container_width=True,
        type="primary" if st.session_state.selected_page == "Overview" else "secondary"
    ):
        st.session_state.selected_page = "Overview"
        st.rerun()

    # Statistics
    if st.button(
        "📊  Statistics",
        key="nav_Statistics",
        use_container_width=True,
        type="primary" if st.session_state.selected_page == "Statistics" else "secondary"
    ):
        st.session_state.selected_page = "Statistics"
        st.rerun()

    # Statistics submenu
    if st.session_state.selected_page == "Statistics":
        for stat in ["Documents", "Chat", "Evaluation"]:
            if st.button(
                f"   ↳  {stat}",
                key=f"stat_{stat}",
                use_container_width=True,
                type="primary" if st.session_state.statistics_page == stat else "secondary"
            ):
                st.session_state.statistics_page = stat
                st.rerun()

    ## Usage
    if st.button(
        "📈  Usage",
        key="nav_Usage",
        use_container_width=True,
        type="primary" if st.session_state.selected_page == "Usage" else "secondary"
    ):
        st.session_state.selected_page = "Usage"
        st.rerun()

    # Usage submenu
    if st.session_state.selected_page == "Usage":
        for usage_tab in ["Chat", "Evaluation"]:
            if st.button(
                f"   ↳  {usage_tab}",
                key=f"usage_{usage_tab}",
                use_container_width=True,
                type="primary" if st.session_state.usage_page == usage_tab else "secondary"
            ):
                st.session_state.usage_page = usage_tab
                st.rerun()

    # Chat
    if st.button(
        "💬  Chat",
        key="nav_Chat",
        use_container_width=True,
        type="primary" if st.session_state.selected_page == "Chat" else "secondary"
    ):
        st.session_state.selected_page = "Chat"
        st.rerun()

    # =====================================
    # FOOTER
    # =====================================

    st.markdown("<div style='height:100px;'></div>", unsafe_allow_html=True)

    st.markdown(
        """
        <div style="text-align:center; color:#B9A8C9; font-size:12px;">
            AI-powered research paper analysis
        </div>
        """,
        unsafe_allow_html=True
    )


# Display selected page
if st.session_state.selected_page == "Overview":
    overview()
elif st.session_state.selected_page == "Statistics":
    statistics()
elif st.session_state.selected_page == "Usage":
    usage()
elif st.session_state.selected_page == "Chat":
    chat()
