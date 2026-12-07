import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from rag_project.app.database import get_db
from rag_project.app.schemas import DocumentResponse
from rag_project.app.services import process_document

router = APIRouter(
    prefix='/documents', tags=['Documents']
)


@router.post('/upload', response_model=DocumentResponse)
def upload_document(
    file: UploadFile = File(...),  # noqa: B008
    db: Session = Depends(get_db),  # noqa: B008
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False
        ) as temp_file:
            shutil.copyfileobj(file.file, temp_file)
            pdf_path = Path(temp_file.name)

        document = process_document(pdf_path, db)

        return DocumentResponse(
            document_id=document.id,
            filename=document.filename,
            status_load_pdf=document.status_load_pdf,
            status_prase_pdf=document.status_prase_pdf,
            status_create_vector=document.status_create_vector,
        )

    except Exception as e:
        print(f"Upload error: {e}")
        raise

    finally:
        file.file.close()

        if "pdf_path" in locals() and pdf_path.exists():
            pdf_path.unlink()