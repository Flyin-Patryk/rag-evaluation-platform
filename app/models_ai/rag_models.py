import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings

from rag_project.app.config import RAGConfig
from rag_project.app.schemas import Answer

load_dotenv()

GROQ_API_KEY = os.getenv('GROQ_API_KEY')

embed_model = HuggingFaceEmbeddings(
    model_name=RAGConfig.EMBEDDING_MODEL,
    encode_kwargs={"normalize_embeddings": True}
)

llm = ChatGroq(
    model=RAGConfig.LLM_MODEL,
    api_key=GROQ_API_KEY,
    temperature=RAGConfig.TEMPERATURE,
    max_tokens=RAGConfig.MAX_TOKENS,
    reasoning_effort=RAGConfig.REASONING_EFFORT,
).with_structured_output(Answer, method="json_schema", include_raw=True)