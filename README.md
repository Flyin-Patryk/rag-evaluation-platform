# RAG Evaluation Platform

A document-based Question Answering system that uses **Retrieval-Augmented Generation (RAG)** and Large Language Models (LLMs) to answer questions based on scientific PDF articles in English.

The project focuses not only on generating answers but also on evaluating the quality of the RAG pipeline, monitoring processing performance, and tracking LLM token usage.

## Key Features

- **PDF processing** – extracting and preprocessing text from scientific articles.
- **RAG-based Question Answering** – retrieving relevant document fragments and generating answers using an LLM.
- **Answer evaluation** – assessing generated answers using RAGAS metrics.
- **Processing monitoring** – tracking the status and execution time of individual processing stages.
- **Token usage monitoring** – tracking input, reasoning, and output tokens.
- **REST API** – exposing document processing, chat, and evaluation functionality.
- **Streamlit interface** – providing an interactive interface for using and monitoring the platform.

## System Architecture

The application is organized around three main processing graphs implemented using LangGraph:

### 1. Document Graph (`document_graph`)

Responsible for document ingestion and preparation:

- Loading a PDF document.
- Extracting and preprocessing text.
- Creating document chunks and embeddings.
- Building a vector store used for information retrieval.

### 2. Chat Graph (`chat_graph`)

Responsible for answering user questions:

- Receiving a user question.
- Retrieving relevant content from the vector store.
- Providing retrieved context to the LLM.
- Generating an answer based exclusively on the document context.

If the document does not contain sufficient information to answer a question, the system is designed to return an empty answer rather than rely on external knowledge.

### 3. Evaluation Graph (`evaluation_graph`)

Responsible for evaluating generated answers using RAGAS metrics:

- **Faithfulness** – measures whether the answer is supported by the retrieved context.
- **Context Relevance** – evaluates the relevance of the retrieved context to the question.
- **Answer Relevancy** – measures how relevant the generated answer is to the user's question.

## Monitoring and Evaluation

Each processing stage records its execution status (`True` / `False`) and processing time.

The chat and evaluation processes additionally track token usage, including input, reasoning, and output tokens.

This information makes it possible to analyze processing performance, identify potential bottlenecks, and monitor LLM usage costs.

## Streamlit Interface

The application provides a Streamlit interface with the following sections:

- **Overview** – introduction to the platform and its functionality.
- **Statistics** – processing statistics for individual graphs.
- **Usage** – token usage and processing time statistics.
- **Chat** – PDF upload, interactive question answering, and answer evaluation.

## Project Structure

```text
.
├── alembic/                  # Database migrations
├── app/
│   ├── api/                  # REST API endpoints
│   ├── graphs/               # LangGraph workflows
│   ├── models_ai/            # LLM and evaluation models
│   ├── nodes/                # Individual graph nodes
│   ├── prompts/              # LLM prompts
│   ├── config.py
│   ├── crud.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── services.py
├── streamlit/                # Streamlit application
│   ├── Chat.py
│   ├── Statistic.py
│   ├── Usage.py
│   └── app.py
├── docs/                     # Project documentation and visuals
│   └── screenshots/
│       ├── chat/             # Chat interface screenshots
│       ├── statistics/       # Statistics screenshots
│       ├── usage/            # Token usage screenshots
│       └── graphs/           # LangGraph workflow diagrams
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── requirements.txt
└── README.md
```

## Current Limitations

- **Single-document workflow** – the application currently supports working with one PDF document at a time.
- **No external knowledge retrieval** – the LLM does not use internet access to supplement document content.
- **Limited conversational context** – previous questions are not used as conversational context for subsequent questions.
- **No permanent PDF storage** – uploaded PDF files are temporarily stored during processing and then deleted.
- **In-memory vector store** – document embeddings and the vector store are not permanently persisted.

## Future Improvements

- Implement user authentication and authorization.
- Introduce role-based access control.
- Expand and customize monitoring dashboards.
- Improve PDF text extraction and preprocessing.
- Extend document management to support multiple documents.
- Implement conversational memory and multi-turn interactions.
- Improve evaluation and cost-monitoring capabilities.

## Technologies

- Python
- FastAPI
- Streamlit
- LangGraph
- LangChain
- RAGAS
- PostgreSQL
- Docker
- Alembic

## Running the Application

The application is containerized using Docker Compose.

```bash
docker compose up -d --build
```

To stop the application:

```bash
docker compose down
```


## Application Screenshots

### Overview

![Overview](docs/screenshots/overview/overview.png)

### Chat

![Upload file](docs/screenshots/chat/Upload%20file.png)
![PDF uploaded](docs/screenshots/chat/After%20uploaded%20file.png)
![Conversation window](docs/screenshots/chat/conversation%20window.png)
![Chat conversation](docs/screenshots/chat/conversation.png)
![Answer evaluation](docs/screenshots/chat/evaluation%20answer.png)

## Statistics

### Chat Statistics

![Chat Statistics 1](docs/screenshots/statistics/statistics%20-%20chat%201.png)

![Chat Statistics 2](docs/screenshots/statistics/statistics%20-%20chat%202.png)

### Document Processing Statistics

![Document Statistics 1](docs/screenshots/statistics/statistics%20-%20document.png)

![Document Statistics 2](docs/screenshots/statistics/statistics%20-%20document%202.png)

![Document Statistics 3](docs/screenshots/statistics/statistics%20-%20document%203.png)

### Evaluation Statistics

![Evaluation Statistics 1](docs/screenshots/statistics/statistics%20-%20evaluation%201.png)

![Evaluation Statistics 2](docs/screenshots/statistics/statistics%20-%20evaluation%202.png)

## Usage

### Chat Usage

![Chat Usage 1](docs/screenshots/usage/usage%20-%20chat%201.png)

![Chat Usage 2](docs/screenshots/usage/usage%20-%20chat%202.png)

![Chat Usage 3](docs/screenshots/usage/usage%20-%20chat%203.png)

### Evaluation Usage

![Evaluation Usage 1](docs/screenshots/usage/usage%20-%20evaluation%201.png)

![Evaluation Usage 2](docs/screenshots/usage/usage%20-%20evaluation%202.png)

![Evaluation Usage 3](docs/screenshots/usage/usage%20-%20evaluation%203.png)

## Graphs

### Document Graph

![Document Graph](docs/screenshots/graphs/document%20graph.png)

### Chat Graph

![Chat Graph](docs/screenshots/graphs/chat%20graph.png)

### Evaluation Graph

![Evaluation Graph](docs/screenshots/graphs/evaluation%20graph.png)
