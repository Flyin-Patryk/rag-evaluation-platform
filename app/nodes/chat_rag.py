import time
from pathlib import Path

import yaml
from langchain_core.prompts import ChatPromptTemplate

from rag_project.app.config import RAGConfig
from rag_project.app.models_ai.rag_models import llm
from rag_project.app.schemas import ChatState

PROMPT_PATH = (
    Path(__file__).parent.parent
    / "prompts"
    / "rag_prompt.yml"
)

with open(PROMPT_PATH, "r", encoding="utf-8") as file:
    prompt_config = yaml.safe_load(file)

prompt = ChatPromptTemplate.from_template(
    prompt_config["system_prompt"]
)

def get_retriever(state: ChatState) -> ChatState:
    """This node return retriever"""
    try:
        start_time = time.perf_counter()
        retriever = state['vector_store'].as_retriever(
            search_kwargs={"k":RAGConfig.RETRIEVER_K}
        )
        state['retrieved_docs'] = retriever.invoke(state['question'])
        state['status_retrieve'] = bool(state['retrieved_docs'])
        state['error_retrieve'] = None
        print("Documents were retrieved successfully.")

    except Exception as e:  # noqa: BLE001
        state['retrieved_docs'] = []
        state['status_retrieve'] = False
        state['error_retrieve'] = str(e)
        print(f"Failed to retrieve Documents: {e}.")

    finally:
        state['time_retriever'] = round(time.perf_counter() - start_time, 5)
    return state

def generate_answer(state: ChatState) -> ChatState:
    """This node generate answer"""
    try:
        start_time = time.perf_counter()
        context =  "\n\n".join(doc.page_content for doc in state['retrieved_docs'])

        chain = prompt | llm

        response = chain.invoke({
                "context": context,
                "question": state["question"]
            })

        state["answer"] = response["parsed"]
        usage = response["raw"].usage_metadata
  
        state["status_generate_answer"] = True
        state["input_tokens"] = usage.get("input_tokens")
        state["output_tokens"] = usage.get("output_tokens")
        state["reasoning_tokens"] = (
            usage.get("output_token_details", {}).get("reasoning")
        )
        state["total_tokens"] = usage.get("total_tokens")

        print("Answer was generated successfully.")
        
    except Exception as e:  # noqa: BLE001
        state["answer"] = None
        state["status_generate_answer"] = False
        print(f"Answer generation error: {e}")
    finally:
        state['time_generate_answer'] = round(time.perf_counter() - start_time, 5)

    return state