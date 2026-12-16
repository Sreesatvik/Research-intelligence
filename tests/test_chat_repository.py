
import uuid

import pytest
from sqlalchemy import delete

from db.session import SessionLocal, engine
from models.user import User as UserModel
from models.research_object import ResearchObject
from models.conversations import Conversation, ConversationMessage
from repositories.chat_repository import ChatRepository


# Never run these write tests against the production database.
if engine.url.database != "research_intelligence_test":
    pytest.skip(
        "Chat repository tests require research_intelligence_test",
        allow_module_level=True,
    )


@pytest.fixture
def chat_context():
    email = f"chat-test-{uuid.uuid4().hex}@example.com"

    with SessionLocal() as session:
        with session.begin():
            user = UserModel(
                email=email,
                password_hash="test-password-hash",
            )
            session.add(user)
            session.flush()
            user_id = user.id

    repository = ChatRepository()

    try:
        yield repository, str(user_id)
    finally:
        with SessionLocal() as session:
            with session.begin():
                session.execute(
                    delete(ConversationMessage).where(
                        ConversationMessage.owner_id == user_id
                    )
                )
                session.execute(
                    delete(Conversation).where(
                        Conversation.owner_id == user_id
                    )
                )
                session.execute(
                    delete(ResearchObject).where(
                        ResearchObject.owner_id == user_id
                    )
                )
                session.execute(
                    delete(UserModel).where(UserModel.id == user_id)
                )


def test_create_and_get_chat(chat_context):
    repository, user_id = chat_context

    created = repository.create(user_id)

    assert created is not None
    assert created["id"]
    assert created["title"] == "New chat"

    chat = repository.get(user_id, created["id"])

    assert chat is not None
    assert chat["id"] == created["id"]
    assert chat["title"] == "New chat"
    assert chat["messages"] == []


def test_list_chats(chat_context):
    repository, user_id = chat_context

    first = repository.create(user_id)
    second = repository.create(user_id, "Second chat")

    chats = repository.list(user_id)
    chat_ids = {chat["id"] for chat in chats}

    assert first["id"] in chat_ids
    assert second["id"] in chat_ids


def test_chat_is_private_to_its_owner(chat_context):
    repository, user_id = chat_context

    created = repository.create(user_id)
    other_user_id = str(int(user_id) + 999999)

    assert repository.get(other_user_id, created["id"]) is None
    assert repository.list(other_user_id) == []
    assert repository.is_untitled(other_user_id, created["id"]) is False


def test_rename_chat(chat_context):
    repository, user_id = chat_context

    created = repository.create(user_id)
    repository.rename(user_id, created["id"], "Updated research")

    chat = repository.get(user_id, created["id"])

    assert chat["title"] == "Updated research"


def test_delete_chat_hides_it_from_owner(chat_context):
    repository, user_id = chat_context

    created = repository.create(user_id)
    repository.delete(user_id, created["id"])

    assert repository.get(user_id, created["id"]) is None
    assert created["id"] not in {
        chat["id"] for chat in repository.list(user_id)
    }


def test_is_untitled(chat_context):
    repository, user_id = chat_context

    created = repository.create(user_id)

    assert repository.is_untitled(user_id, created["id"]) is True

    repository.rename(user_id, created["id"], "My research")

    assert repository.is_untitled(user_id, created["id"]) is False


def test_add_and_get_messages_in_sequence(chat_context):
    repository, user_id = chat_context

    chat = repository.create(user_id)

    first_id = repository.add_message(
        user_id,
        chat["id"],
        "user",
        "What is retrieval augmented generation?",
        meta={"mode": "ask"},
    )

    second_id = repository.add_message(
        user_id,
        chat["id"],
        "assistant",
        "It combines retrieval with generation.",
        status="done",
        meta={"sources": ["paper-1"]},
    )

    messages = repository.get(user_id, chat["id"])["messages"]

    assert len(messages) == 2
    assert messages[0]["id"] == first_id
    assert messages[0]["role"] == "user"
    assert messages[0]["status"] == "done"
    assert messages[0]["meta"] == {"mode": "ask"}

    assert messages[1]["id"] == second_id
    assert messages[1]["role"] == "assistant"
    assert messages[1]["content"] == "It combines retrieval with generation."
    assert messages[1]["meta"] == {"sources": ["paper-1"]}


def test_empty_running_assistant_message_and_background_update(chat_context):
    repository, user_id = chat_context

    chat = repository.create(user_id)

    message_id = repository.add_message(
        user_id,
        chat["id"],
        "assistant",
        "",
        status="running",
        meta={"job_id": "job-123"},
    )

    pending = repository.get(user_id, chat["id"])["messages"][0]

    assert pending["id"] == message_id
    assert pending["content"] == ""
    assert pending["status"] == "running"

    repository.update_message(
        message_id,
        content="Research completed.",
        status="done",
        meta={"result": "success"},
    )

    completed = repository.get(user_id, chat["id"])["messages"][0]

    assert completed["content"] == "Research completed."
    assert completed["status"] == "done"
    assert completed["meta"] == {"result": "success"}


def test_update_message_status_to_failed(chat_context):
    repository, user_id = chat_context

    chat = repository.create(user_id)

    message_id = repository.add_message(
        user_id,
        chat["id"],
        "assistant",
        "",
        status="running",
    )

    repository.update_message(
        message_id,
        content="The research could not be completed.",
        status="failed",
    )

    message = repository.get(user_id, chat["id"])["messages"][0]

    assert message["status"] == "failed"
    assert message["content"] == "The research could not be completed."


def test_message_meta(chat_context):
    repository, user_id = chat_context

    chat = repository.create(user_id)

    message_id = repository.add_message(
        user_id,
        chat["id"],
        "assistant",
        "Answer",
        meta={"sources": ["source-a"], "tokens": 120},
    )

    assert repository.message_meta(message_id) == {
        "sources": ["source-a"],
        "tokens": 120,
    }


def test_add_message_to_another_users_chat_returns_none(chat_context):
    repository, user_id = chat_context

    chat = repository.create(user_id)
    other_user_id = str(int(user_id) + 999999)

    result = repository.add_message(
        other_user_id,
        chat["id"],
        "user",
        "This must not be saved.",
    )

    assert result is None
    assert repository.get(user_id, chat["id"])["messages"] == []


def test_recover_pending_messages_after_restart(chat_context):
    repository, user_id = chat_context

    chat = repository.create(user_id)

    pending_id = repository.add_message(
        user_id,
        chat["id"],
        "assistant",
        "",
        status="running",
    )

    completed_id = repository.add_message(
        user_id,
        chat["id"],
        "assistant",
        "Research completed successfully.",
        status="done",
    )

    assert repository.recover_pending_messages() == 1

    messages = repository.get(user_id, chat["id"])["messages"]
    by_id = {message["id"]: message for message in messages}

    assert by_id[pending_id]["status"] == "failed"
    assert by_id[pending_id]["content"] == (
        "This research was interrupted by a server restart. "
        "Ask again to retry."
    )

    assert by_id[completed_id]["status"] == "done"
    assert by_id[completed_id]["content"] == (
        "Research completed successfully."
    )

    assert repository.recover_pending_messages() == 0
