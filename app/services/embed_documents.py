from sqlalchemy import select
from app.database import SessionLocal
from app.models import DocumentChunk
from app.services.embedding import generate_embedding


def generate_document_embeddings():
    db = SessionLocal()

    try:
        chunks = db.scalars(
            select(DocumentChunk).where(
                DocumentChunk.embedding.is_(None)
            )
        ).all()

        print(f"Found {len(chunks)} chunks without embeddings.")

        for chunk in chunks:
            chunk.embedding = generate_embedding(chunk.content)

        db.commit()

        print(f"Successfully generated embeddings for {len(chunks)} chunks.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    generate_document_embeddings()