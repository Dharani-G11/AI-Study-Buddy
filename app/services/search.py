
from sqlalchemy import select
from app.database import SessionLocal
from app.models import DocumentChunk
from app.services.embedding import generate_embedding


def search_similar_chunks(question: str, user_id: int, limit: int = 5):
    db = SessionLocal()

    try:
        question_embedding = generate_embedding(question)

        distance = DocumentChunk.embedding.cosine_distance(
            question_embedding
        ).label("distance")

        statement = (
            select(DocumentChunk, distance)
            .join(DocumentChunk.document)
            .where(
                DocumentChunk.document.has(user_id=user_id),
                DocumentChunk.embedding.is_not(None)
            )
            .order_by(distance)
            .limit(limit)
        )

        results = db.execute(statement).all()

        return [
            {
                "chunk_id": chunk.id,
                "document_id": chunk.document_id,
                "page_number": chunk.page_number,
                "content": chunk.content,
                "distance": float(distance_value)
            }
            for chunk, distance_value in results
        ]

    finally:
        db.close()
