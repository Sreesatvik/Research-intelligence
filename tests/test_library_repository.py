import uuid

import pytest
from sqlalchemy import delete

from db.session import SessionLocal, engine
from models.governance import ObjectDeletionRecord
from models.papers import ResearchDocument, SourceFile
from models.research_object import ResearchObject
from models.user import User as UserModel
from repositories.library_repository import LibraryRepository


if engine.url.database != "research_intelligence_test":
    pytest.skip(
        "Library repository tests require research_intelligence_test",
        allow_module_level=True,
    )


@pytest.fixture
def library_context():
    email = f"library-test-{uuid.uuid4().hex}@example.com"
    with SessionLocal() as session:
        with session.begin():
            user = UserModel(email=email, password_hash="test-password-hash")
            session.add(user)
            session.flush()
            user_id = user.id

    repository = LibraryRepository()
    try:
        yield repository, str(user_id)
    finally:
        with SessionLocal() as session:
            with session.begin():
                session.execute(delete(ObjectDeletionRecord).where(ObjectDeletionRecord.owner_id == user_id))
                session.execute(delete(SourceFile).where(SourceFile.owner_id == user_id))
                session.execute(delete(ResearchDocument).where(ResearchDocument.owner_id == user_id))
                session.execute(delete(ResearchObject).where(ResearchObject.owner_id == user_id))
                session.execute(delete(UserModel).where(UserModel.id == user_id))


def add_document(repository, user_id, suffix="one", file_hash=None, text_hash=None):
    suffix = suffix.replace("/", "_")
    file_hash = file_hash or hashlib.sha256(suffix.encode()).hexdigest()
    text_hash = text_hash or hashlib.sha256(("text-" + suffix).encode()).hexdigest()
    return repository.add(
        user=user_id,
        doc_id=suffix,
        name=suffix + ".txt",
        kind="txt",
        file_hash=file_hash,
        text_hash=text_hash,
        chunk_count=3,
        storage_key=f"library/{suffix}.txt",
        chunks_storage_key=f"library/{suffix}.chunks.json",
        mime_type="text/plain",
        file_size_bytes=100,
        max_documents=30,
    )


import hashlib


def test_add_and_list_creates_research_document_metadata(library_context):
    repository, user_id = library_context
    added = add_document(repository, user_id)

    assert added["id"] == "one"
    assert repository.count(user_id) == 1
    assert repository.documents(user_id)[0]["name"] == "one.txt"


def test_document_is_private_to_owner(library_context):
    repository, user_id = library_context
    add_document(repository, user_id)

    assert repository.retrieve(user_id, "one") is not None
    assert repository.retrieve(str(int(user_id) + 999999), "one") is None
    assert repository.documents(str(int(user_id) + 999999)) == []


def test_duplicate_file_and_text_detection(library_context):
    repository, user_id = library_context
    add_document(repository, user_id)

    assert repository.duplicate_file(user_id, hashlib.sha256(b"one").hexdigest())["id"] == "one"
    assert repository.duplicate_text(
        user_id,
        hashlib.sha256(b"text-one").hexdigest(),
    )["id"] == "one"


def test_document_limit(library_context):
    repository, user_id = library_context
    limited = LibraryRepository()

    limited.add(
        user=user_id,
        doc_id="only",
        name="only.txt",
        kind="txt",
        file_hash=hashlib.sha256(b"only").hexdigest(),
        text_hash=hashlib.sha256(b"only-text").hexdigest(),
        chunk_count=1,
        storage_key="library/only.txt",
        chunks_storage_key="library/only.chunks.json",
        mime_type="text/plain",
        file_size_bytes=10,
        max_documents=1,
    )
    with pytest.raises(RuntimeError, match="library-full"):
        limited.add(
            user=user_id,
            doc_id="second",
            name="second.txt",
            kind="txt",
            file_hash=hashlib.sha256(b"second").hexdigest(),
            text_hash=hashlib.sha256(b"second-text").hexdigest(),
            chunk_count=1,
            storage_key="library/second.txt",
            chunks_storage_key="library/second.chunks.json",
            mime_type="text/plain",
            file_size_bytes=10,
            max_documents=1,
        )


def test_soft_delete_and_reupload(library_context):
    repository, user_id = library_context
    add_document(repository, user_id)
    fingerprint_before = repository.fingerprint(user_id)

    assert repository.delete(user_id, "one") is True
    assert repository.delete(user_id, "one") is False
    assert repository.documents(user_id) == []
    assert repository.retrieve(user_id, "one") is None
    assert repository.duplicate_file(
        user_id,
        hashlib.sha256(b"one").hexdigest(),
    ) is None
    assert repository.fingerprint(user_id) != fingerprint_before

    added = add_document(repository, user_id)
    assert added["id"] == "one"
    assert repository.count(user_id) == 1


def test_invalid_user_id(library_context):
    repository, _ = library_context
    assert repository.documents("alice") == []
    assert repository.retrieve("alice", "one") is None
    with pytest.raises(ValueError, match="valid authenticated user ID"):
        repository.add(
            user="alice",
            doc_id="one",
            name="one.txt",
            kind="txt",
            file_hash=hashlib.sha256(b"one").hexdigest(),
            text_hash=hashlib.sha256(b"one-text").hexdigest(),
            chunk_count=1,
            storage_key="library/one.txt",
            chunks_storage_key="library/one.chunks.json",
            mime_type="text/plain",
            file_size_bytes=10,
            max_documents=30,
        )
