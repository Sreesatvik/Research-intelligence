
import uuid

import pytest
from sqlalchemy import delete

from auth.users import EmailTaken, NO_PASSWORD
from db.session import SessionLocal, engine
from models.user import User as UserModel
from repositories.user_repository import UserRepository


@pytest.fixture
def user_repository():
    if engine.url.database != "research_intelligence_test":
        pytest.skip("Repository integration tests require the isolated test database.")

    repository = UserRepository(session_factory=SessionLocal)
    email = f"repository-test-{uuid.uuid4().hex}@example.com"

    yield repository, email

    with SessionLocal() as session:
        with session.begin():
            session.execute(
                delete(UserModel).where(UserModel.email == email)
            )


def test_create_and_lookup_user(user_repository):
    repository, email = user_repository

    created = repository.create(email, "test-password-hash")

    assert created.email == email
    assert created.password_hash == "test-password-hash"
    assert created.google_sub is None

    found = repository.by_email(email.upper())

    assert found is not None
    assert found.id == created.id
    assert found.email == email


def test_duplicate_email_raises_email_taken(user_repository):
    repository, email = user_repository

    repository.create(email, "first-password-hash")

    with pytest.raises(EmailTaken):
        repository.create(email.upper(), "second-password-hash")


def test_google_account_lookup(user_repository):
    repository, email = user_repository
    google_sub = f"google-{uuid.uuid4().hex}"

    created = repository.create(
        email,
        NO_PASSWORD,
        google_sub=google_sub,
    )

    found = repository.by_google_sub(google_sub)

    assert found is not None
    assert found.id == created.id
    assert found.google_sub == google_sub


def test_link_google_account(user_repository):
    repository, email = user_repository
    google_sub = f"google-{uuid.uuid4().hex}"

    created = repository.create(email, "old-password-hash")

    repository.link_google(created.id, google_sub)

    found = repository.by_google_sub(google_sub)

    assert found is not None
    assert found.id == created.id
    assert found.password_hash == NO_PASSWORD
