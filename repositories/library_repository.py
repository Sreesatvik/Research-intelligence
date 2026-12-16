import hashlib
import json
import re
import uuid
from pathlib import Path

from sqlalchemy import func, select

from db.session import SessionLocal
from models.governance import ObjectDeletionRecord
from models.papers import ResearchDocument, SourceFile
from models.research_object import ResearchObject
from models.user import User


class LibraryRepository:
    """PostgreSQL-backed document metadata repository."""

    def __init__(self, session_factory=SessionLocal):
        self.session_factory = session_factory

    @staticmethod
    def _owner_id(user: str) -> int | None:
        try:
            owner_id = int(user)
        except (TypeError, ValueError):
            return None
        return owner_id if owner_id > 0 else None

    @staticmethod
    def _timestamp(value):
        return value.isoformat() if value else None

    @staticmethod
    def _doc_id(source: SourceFile) -> str:
        stem = Path(source.storage_key).stem
        return re.sub(r"-[0-9a-f]{32}$", "", stem)

    @staticmethod
    def _active_source_statement(owner_id: int):
        return (
            select(SourceFile)
            .join(
                ResearchObject,
                (ResearchObject.id == SourceFile.source_object_id)
                & (ResearchObject.owner_id == SourceFile.owner_id)
                & (ResearchObject.object_type_code == SourceFile.source_object_type),
            )
            .join(
                ResearchDocument,
                (ResearchDocument.id == SourceFile.source_object_id)
                & (ResearchDocument.owner_id == SourceFile.owner_id)
                & (ResearchDocument.object_type_code == "research_document"),
            )
            .where(
                SourceFile.owner_id == owner_id,
                ResearchObject.deleted_at.is_(None),
            )
        )

    @classmethod
    def _document_dict(cls, source: SourceFile) -> dict:
        return {
            "id": cls._doc_id(source),
            "name": source.original_filename,
            "kind": Path(source.storage_key).suffix.lstrip("."),
            "chunks": source.chunk_count or 0,
            "created_at": cls._timestamp(source.uploaded_at),
        }

    def documents(self, user: str) -> list[dict]:
        owner_id = self._owner_id(user)
        if owner_id is None:
            return []
        with self.session_factory() as session:
            sources = session.scalars(
                self._active_source_statement(owner_id).order_by(
                    SourceFile.uploaded_at.desc(),
                    SourceFile.id.desc(),
                )
            ).all()
            return [self._document_dict(source) for source in sources]

    def retrieve(self, user: str, doc_id: str) -> dict | None:
        owner_id = self._owner_id(user)
        if owner_id is None:
            return None
        with self.session_factory() as session:
            sources = session.scalars(self._active_source_statement(owner_id)).all()
            for source in sources:
                if self._doc_id(source) == doc_id:
                    return {
                        **self._document_dict(source),
                        "storage_key": source.storage_key,
                        "chunks_storage_key": source.chunks_storage_key,
                        "file_hash": source.sha256,
                        "text_hash": source.text_sha256,
                    }
        return None

    def duplicate_file(self, user: str, file_hash: str) -> dict | None:
        owner_id = self._owner_id(user)
        if owner_id is None:
            return None
        with self.session_factory() as session:
            sources = session.scalars(self._active_source_statement(owner_id)).all()
            for source in sources:
                if source.sha256 == file_hash:
                    return {"id": self._doc_id(source), "name": source.original_filename}
        return None

    def duplicate_text(self, user: str, text_hash: str) -> dict | None:
        owner_id = self._owner_id(user)
        if owner_id is None:
            return None
        with self.session_factory() as session:
            sources = session.scalars(self._active_source_statement(owner_id)).all()
            for source in sources:
                if source.text_sha256 == text_hash:
                    return {"id": self._doc_id(source), "name": source.original_filename}
        return None

    def count(self, user: str) -> int:
        owner_id = self._owner_id(user)
        if owner_id is None:
            return 0
        with self.session_factory() as session:
            sources = session.scalars(self._active_source_statement(owner_id)).all()
            return len(sources)

    def add(
        self,
        user: str,
        doc_id: str,
        name: str,
        kind: str,
        file_hash: str,
        text_hash: str,
        chunk_count: int,
        storage_key: str,
        chunks_storage_key: str,
        mime_type: str,
        file_size_bytes: int,
        max_documents: int,
    ) -> dict:
        owner_id = self._owner_id(user)
        if owner_id is None:
            raise ValueError("A valid authenticated user ID is required.")

        object_id = uuid.uuid4()
        with self.session_factory() as session:
            with session.begin():
                owner = session.scalar(
                    select(User).where(User.id == owner_id).with_for_update()
                )
                if owner is None:
                    raise ValueError("The document owner does not exist.")

                sources = session.scalars(self._active_source_statement(owner_id)).all()
                if len(sources) >= max_documents:
                    raise RuntimeError("library-full")
                for source in sources:
                    if source.sha256 == file_hash:
                        raise RuntimeError("duplicate-file")
                    if source.text_sha256 == text_hash:
                        raise RuntimeError("duplicate-text")
                    if self._doc_id(source) == doc_id:
                        raise RuntimeError("duplicate-document-id")

                collision = session.scalar(
                    select(SourceFile).where(SourceFile.storage_key == storage_key)
                )
                if collision is not None:
                    suffix = uuid.uuid4().hex
                    original = Path(storage_key)
                    storage_key = str(original.with_name(f"{original.stem}-{suffix}{original.suffix}")).replace("\\", "/")
                    chunks = Path(chunks_storage_key)
                    chunks_storage_key = str(chunks.with_name(f"{chunks.stem}-{suffix}{chunks.suffix}")).replace("\\", "/")

                research_object = ResearchObject(
                    id=object_id,
                    owner_id=owner_id,
                    object_type_code="research_document",
                )
                session.add(research_object)
                session.flush()

                document = ResearchDocument(
                    id=object_id,
                    owner_id=owner_id,
                    object_type_code="research_document",
                    title=name[:200],
                    description=None,
                    document_kind="other",
                )
                session.add(document)

                source = SourceFile(
                    id=uuid.uuid4(),
                    owner_id=owner_id,
                    source_object_id=object_id,
                    source_object_type="research_document",
                    original_filename=name[:200],
                    storage_key=storage_key,
                    sha256=file_hash,
                    text_sha256=text_hash,
                    chunks_storage_key=chunks_storage_key,
                    chunk_count=chunk_count,
                    file_size_bytes=file_size_bytes,
                    mime_type=mime_type,
                    file_role="primary",
                    is_primary=True,
                    processing_eligible=True,
                )
                session.add(source)
                session.flush()
                result = self._document_dict(source)
            return result

    def delete(self, user: str, doc_id: str) -> bool:
        owner_id = self._owner_id(user)
        if owner_id is None:
            return False

        with self.session_factory() as session:
            with session.begin():
                owner = session.scalar(
                    select(User).where(User.id == owner_id).with_for_update()
                )
                if owner is None:
                    return False

                sources = session.scalars(self._active_source_statement(owner_id)).all()
                source = next(
                    (item for item in sources if self._doc_id(item) == doc_id),
                    None,
                )
                if source is None:
                    return False

                research_object = session.scalar(
                    select(ResearchObject).where(
                        ResearchObject.id == source.source_object_id,
                        ResearchObject.owner_id == owner_id,
                        ResearchObject.deleted_at.is_(None),
                    )
                )
                if research_object is None:
                    return False

                research_object.deleted_at = func.now()
                research_object.deleted_by = owner_id
                research_object.updated_at = func.now()

                deletion_number = (
                    session.scalar(
                        select(func.coalesce(func.max(ObjectDeletionRecord.deletion_number), 0))
                        .where(
                            ObjectDeletionRecord.object_id == research_object.id,
                            ObjectDeletionRecord.owner_id == owner_id,
                        )
                    )
                    or 0
                ) + 1
                session.add(
                    ObjectDeletionRecord(
                        id=uuid.uuid4(),
                        object_id=research_object.id,
                        owner_id=owner_id,
                        deletion_number=deletion_number,
                        deleted_by=owner_id,
                        reason="library_document_delete",
                    )
                )
            return True

    def fingerprint(self, user: str) -> str:
        owner_id = self._owner_id(user)
        if owner_id is None:
            return hashlib.sha1(b"[]").hexdigest()[:10]
        with self.session_factory() as session:
            sources = session.scalars(
                self._active_source_statement(owner_id).order_by(SourceFile.id)
            ).all()
            rows = [
                (self._doc_id(source), source.uploaded_at.isoformat())
                for source in sources
            ]
        return hashlib.sha1(json.dumps(rows).encode()).hexdigest()[:10]
