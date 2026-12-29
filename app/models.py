
from datetime import datetime

from sqlalchemy import (
    String, Integer, Boolean,
    DateTime, ForeignKey, func, Text
)

from sqlalchemy.orm import (
    Mapped, mapped_column, relationship
)

from app.database import Base

from pgvector.sqlalchemy import Vector


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    documents: Mapped[list["Document"]] = relationship(
        back_populates="owner",
        cascade="all, delete-orphan"
    )


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    filename: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(50), default="uploaded"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    owner: Mapped["User"] = relationship(
        back_populates="documents"
    )

    chunks: Mapped[list["DocumentChunk"]] = relationship(
    back_populates="document",
    cascade="all, delete-orphan"
    )

class DocumentChunk(Base):
        __tablename__ = "document_chunks"
        id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
        document_id: Mapped[int] = mapped_column(ForeignKey("documents.id"), nullable=False, index=True)
        chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
        page_number: Mapped[int] = mapped_column(Integer, nullable=False)
        content: Mapped[str] = mapped_column(Text, nullable=False)

        embedding: Mapped[list[float] | None] = mapped_column(
        Vector(384),
        nullable=True)

        document: Mapped["Document"] = relationship(back_populates="chunks")
