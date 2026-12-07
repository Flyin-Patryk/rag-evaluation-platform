class RAGConfig:
    EMBEDDING_MODEL = "intfloat/multilingual-e5-base"
    LLM_MODEL = "openai/gpt-oss-20b"

    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    RETRIEVER_K = 3

    TEMPERATURE = 0
    MAX_TOKENS = 250
    REASONING_EFFORT = "low"


class EvaluationConfig:
    LLM_MODEL = "openai/gpt-oss-20b"
    EMBEDDING_MODEL = "intfloat/multilingual-e5-base"
    PROVIDER = 'groq'

    MAX_TOKENS = 1500
    REASONING_EFFORT = "low"
    ANSWER_RELEVANCY_STRICTNESS = 1