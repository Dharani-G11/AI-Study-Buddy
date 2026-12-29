
import fitz

from pydantic import BaseModel
from app.services.rag import answer_question

from app.services.evaluation import evaluate_answer

from app.services.teaching import generate_lesson

from app.services.adaptive import adaptive_learning

from app.services.quiz import generate_quiz

from app.services.embedding import generate_embedding

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Document, DocumentChunk
from app.routers.auth import get_current_user
from app.services.chunking import split_text_into_chunks


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

class QuestionRequest(BaseModel):
    question: str

class TeachingRequest(BaseModel):
    question: str

class EvaluationRequest(BaseModel):
    lesson: str
    check_question: str
    learner_answer: str

class AdaptiveRequest(BaseModel):
    lesson: str
    check_question: str
    learner_answer: str

class QuizRequest(BaseModel):
    question: str

# GET: Retrieve documents belonging to the logged-in user
@router.get("/")
def get_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    documents = db.scalars(
        select(Document).where(
            Document.user_id == current_user.id
        )
    ).all()

    return documents


# POST: Upload and process a PDF

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    # Step 1: Validate uploaded file
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # Step 2: Read PDF
    pdf_bytes = await file.read()

    if not pdf_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty"
        )

    if len(pdf_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="PDF must be smaller than 10 MB"
        )

    # Step 3: Extract PDF text
    try:
        pdf = fitz.open(
            stream=pdf_bytes,
            filetype="pdf"
        )

        extracted_pages = []

        for page_number, page in enumerate(pdf, start=1):
            page_text = page.get_text("text")

            extracted_pages.append({
                "page_number": page_number,
                "text": page_text
            })

        total_pages = len(pdf)
        pdf.close()

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read this PDF file"
        )

    # Step 4: Validate extracted text
    total_text = "\n".join(
        page["text"] for page in extracted_pages
    ).strip()

    if not total_text:
        raise HTTPException(
            status_code=400,
            detail="No readable text found in PDF"
        )

    # Step 5: Split text into chunks
    all_chunks = []

    for page in extracted_pages:
        page_chunks = split_text_into_chunks(page["text"])

        for chunk in page_chunks:
            all_chunks.append({
                "chunk_index": len(all_chunks),
                "page_number": page["page_number"],
                "content": chunk
            })

    # Step 6: Create document record
    new_document = Document(
        user_id=current_user.id,
        filename=file.filename,
        status="processing"
    )

    try:
        db.add(new_document)
        db.flush()

        # Step 7: Generate embeddings and create chunk records
        chunk_records = []

        for chunk in all_chunks:

            embedding = generate_embedding(
                chunk["content"]
            )

            chunk_record = DocumentChunk(
                document_id=new_document.id,
                chunk_index=chunk["chunk_index"],
                page_number=chunk["page_number"],
                content=chunk["content"],
                embedding=embedding
            )

            chunk_records.append(chunk_record)

        # Step 8: Save document and embedded chunks
        db.add_all(chunk_records)

        new_document.status = "processed"

        db.commit()
        db.refresh(new_document)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to process document and generate embeddings"
        )

    # Step 9: Return response
    return {
        "document_id": new_document.id,
        "filename": new_document.filename,
        "total_pages": total_pages,
        "total_chunks": len(chunk_records),
        "status": new_document.status
    }


@router.post("/ask")
async def ask_question(
    request: QuestionRequest,
    current_user: User = Depends(get_current_user)
):
    result = await answer_question(
        question=request.question,
        user_id=current_user.id
    )

    return result


@router.post("/teach")
async def teach_concept(
    request: TeachingRequest,
    current_user: User = Depends(get_current_user)
):
    result = await generate_lesson(
        question=request.question,
        user_id=current_user.id
    )

    return result


@router.post("/evaluate")
async def evaluate_student_answer(
    request: EvaluationRequest,
    current_user: User = Depends(get_current_user)
):
    result = await evaluate_answer(
        lesson=request.lesson,
        check_question=request.check_question,
        learner_answer=request.learner_answer
    )

    return result

@router.post("/adaptive")
async def adaptive_endpoint(
    request: AdaptiveRequest,
    current_user: User = Depends(get_current_user)
):
    return await adaptive_learning(
        lesson=request.lesson,
        check_question=request.check_question,
        learner_answer=request.learner_answer
    )

@router.post("/quiz")
async def create_quiz(
    request: QuizRequest,
    current_user: User = Depends(get_current_user)
):
    result = await generate_quiz(
        question=request.question,
        user_id=current_user.id
    )

    return result