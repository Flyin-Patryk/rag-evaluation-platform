FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . ./rag_project

ENV PYTHONPATH=/app

EXPOSE 8000
EXPOSE 8501

CMD ["uvicorn", "rag_project.app.main:app", "--host", "0.0.0.0", "--port", "8000"]