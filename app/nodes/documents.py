import re
import time

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag_project.app.config import RAGConfig
from rag_project.app.models_ai.rag_models import embed_model
from rag_project.app.schemas import DocumentState


def load_pdf(state: DocumentState) -> DocumentState:
    """This function load pdf file from path, returns pages and status_load_pdfs"""
    try:
        start_time = time.perf_counter()
        loader = PyPDFLoader(state['pdf_path'])
        state['pages'] = loader.load()
        state['status_load_pdf'] = bool(state['pages'])
        state["error_pdf_loader"] = None
        print("File was read successfully.")

    except Exception as e:  # noqa: BLE001
        state['pages'] = []
        state['status_load_pdf'] = False
        state['error_pdf_loader'] = str(e)
        print(f"Failed to read PDF: {e}")

    finally:
        state['time_load_pdf'] = round(time.perf_counter() - start_time, 5)

    return state


def praser_pdf(state: DocumentState) -> DocumentState:
    """This node parses PDF and extracts cleaned text."""
    try:
        start_time = time.perf_counter()
        text = "\n".join(page.page_content for page in state['pages'])

        introduction_pattern = re.compile(
            r"(?im)^\s*(?:\d+(?:\.\d+)*\.?\s*)?Introduction\s*$"
        )

        match = introduction_pattern.search(text)

        if match:
            text = text[match.end():]

        text = re.split(
            r"(?im)^\s*\d*\.?\s*(?:References|Bibliography|Literature Cited|"
            r"Works Cited|List of References)\s*$",
            text,
            maxsplit=1
        )[0]

        text = re.sub(r"https?://\S+|www\.\S+", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\[\s*\d+(?:\s*[,–-]\s*\d+)*\s*\]", "", text)
        text = re.sub(
            r"(?im)^\s*(?:Figure|Fig\.|Table|Scheme|Chart)\s*"
            r"\d+[A-Za-z]?(?:[.:]\s*|\s+).*$",
            "",
            text
        )
        text = re.sub(
            r"(?im)^.*(?:ScienceDirect|Procedia Computer Science|"
            r"Elsevier|Peer-review under responsibility|"
            r"This is an open access article|"
            r"creativecommons\.org|Available online at).*$",
            "",
            text
        )
        text = re.sub(r"(?im)^\s*\d+(?:\.\d+)*\.?\s+[A-Z][^\n]{0,100}\s*$", "", text)
        text = re.sub(r"\s+([.,;:!?])", r"\1", text)
        text = re.sub(r"[ \t]+\n", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = text.strip()
        if not text:
            raise ValueError("Parsing returned empty text.")
        metadata = dict(state['pages'][0].metadata) if state['pages'] else {}

        state['parsed_pdf'] = Document(
            page_content=text,
            metadata=metadata
        )
        state['status_prase_pdf'] = bool(text)
        state['error_prase_pdf'] = None
        print("Document was parsed successfully.")

    except Exception as e:  # noqa: BLE001
        state['parsed_pdf'] = None
        state['status_prase_pdf'] = False
        state['error_prase_pdf'] = str(e)
        print(f"Failed parsed pdf {e}.")
    finally:
        state['time_prase_pdf'] = round(time.perf_counter() - start_time, 5)
        
    return state

def create_vector_store(state: DocumentState) -> DocumentState:
    """Split documents, create embedding and store them in memory"""

    try:
        start_time = time.perf_counter()
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=RAGConfig.CHUNK_SIZE,
            chunk_overlap=RAGConfig.CHUNK_OVERLAP
        )
        state['chunked_docs'] = splitter.split_documents([state['parsed_pdf']])

        vector_store = InMemoryVectorStore(embedding=embed_model)
        vector_store.add_documents(state['chunked_docs'])

        state["vector_store"] = vector_store
        state["status_create_vector_store"] = bool(state['chunked_docs'])
        state["error_create_vector_store"] = None
        print("Vector store was created successfully.")

    except Exception as e:  # noqa: BLE001
        state['chunked_docs'] = []
        state["vector_store"] = None
        state["status_create_vector_store"] = False
        state["error_create_vector_store"] = str(e)
        print(f"Failed to create Vector store {e}.")

    finally:
        state['time_create_vector'] = round(time.perf_counter() - start_time,5)
    return state
