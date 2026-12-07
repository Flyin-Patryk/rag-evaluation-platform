from fastapi import FastAPI

from rag_project.app.api.chat_router import router as chat_router
from rag_project.app.api.document_router import router as documents_router
from rag_project.app.api.evaluation_router import router as evaluation_router
from rag_project.app.database import Base, engine

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title = 'RAG Evaluation Platform',
    description = 'Rag application with evaluation capabilites',
    version='0.1.0'
)

@app.get('/health')
def health_check():
    return {'status': 'ok'}

app.include_router(documents_router, prefix="/api")
app.include_router(chat_router, prefix="/api")
app.include_router(evaluation_router, prefix="/api")

