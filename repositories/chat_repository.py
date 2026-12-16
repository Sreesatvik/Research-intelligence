
import uuid

from sqlalchemy import func, select
from db.session import SessionLocal
from models.conversations import Conversation, ConversationMessage
from models.research_object import ResearchObject


TITLE_LENGTH = 60

_TO_DB_STATUS = {
    "running": "pending",
    "done": "complete",
    "failed": "failed",
}

_FROM_DB_STATUS = {
    "pending": "running",
    "complete": "done",
    "failed": "failed",
}

_PENDING_CONTENT = "__CHAT_PENDING_RESPONSE__"


class ChatRepository:
    """PostgreSQL-backed conversation repository."""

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
    def _uuid(value: str | uuid.UUID) -> uuid.UUID | None:
        try:
            return value if isinstance(value, uuid.UUID) else uuid.UUID(str(value))
        except (TypeError, ValueError, AttributeError):
            return None

    @staticmethod
    def _timestamp(value):
        return value.isoformat() if value else None

    @staticmethod
    def _summary(conversation: Conversation) -> dict:
        return {
            "id": str(conversation.id),
            "title": conversation.title,
            "updated_at": ChatRepository._timestamp(
                conversation.updated_at
            ),
        }

    @staticmethod
    def _message_dict(message: ConversationMessage) -> dict:
        content = message.content

        if content == _PENDING_CONTENT:
            content = ""

        return {
            "id": str(message.id),
            "role": message.role,
            "content": content,
            "status": _FROM_DB_STATUS[message.status],
            "meta": message.metadata_json or {},
            "created_at": ChatRepository._timestamp(message.created_at),
        }

    @staticmethod
    def _active_conversation_statement(
        owner_id: int,
        conversation_id: uuid.UUID,
    ):
        return (
            select(Conversation)
            .join(
                ResearchObject,
                (ResearchObject.id == Conversation.id)
                & (ResearchObject.owner_id == Conversation.owner_id)
                & (
                    ResearchObject.object_type_code
                    == Conversation.object_type_code
                ),
            )
            .where(
                Conversation.id == conversation_id,
                Conversation.owner_id == owner_id,
                Conversation.status == "active",
                ResearchObject.deleted_at.is_(None),
            )
        )

    def create(self, user: str, title: str = "New chat") -> dict:
        owner_id = self._owner_id(user)

        if owner_id is None:
            raise ValueError("A valid authenticated user ID is required.")

        normalized_title = title.strip()[:TITLE_LENGTH] or "New chat"
        object_id = uuid.uuid4()

        with self.session_factory() as session:
            with session.begin():
                research_object = ResearchObject(
                    id=object_id,
                    owner_id=owner_id,
                    object_type_code="conversation",
                )
                session.add(research_object)
                session.flush()

                conversation = Conversation(
                    id=object_id,
                    owner_id=owner_id,
                    object_type_code="conversation",
                    title=normalized_title,
                    status="active",
                )
                session.add(conversation)
                session.flush()

                result = self._summary(conversation)

            return result

    def list(self, user: str) -> list[dict]:
        owner_id = self._owner_id(user)

        if owner_id is None:
            return []

        statement = (
            select(Conversation)
            .join(
                ResearchObject,
                (ResearchObject.id == Conversation.id)
                & (ResearchObject.owner_id == Conversation.owner_id)
                & (
                    ResearchObject.object_type_code
                    == Conversation.object_type_code
                ),
            )
            .where(
                Conversation.owner_id == owner_id,
                Conversation.status == "active",
                ResearchObject.deleted_at.is_(None),
            )
            .order_by(
                Conversation.updated_at.desc(),
                Conversation.id.desc(),
            )
        )

        with self.session_factory() as session:
            conversations = session.scalars(statement).all()
            return [self._summary(item) for item in conversations]

    def get(self, user: str, chat_id: str) -> dict | None:
        owner_id = self._owner_id(user)
        conversation_id = self._uuid(chat_id)

        if owner_id is None or conversation_id is None:
            return None

        with self.session_factory() as session:
            conversation = session.scalar(
                self._active_conversation_statement(
                    owner_id,
                    conversation_id,
                )
            )

            if conversation is None:
                return None

            messages = session.scalars(
                select(ConversationMessage)
                .where(
                    ConversationMessage.conversation_id == conversation_id,
                    ConversationMessage.owner_id == owner_id,
                )
                .order_by(ConversationMessage.sequence_number.asc())
            ).all()

            return {
                **self._summary(conversation),
                "messages": [
                    self._message_dict(message)
                    for message in messages
                ],
            }

    def rename(self, user: str, chat_id: str, title: str) -> bool:
        owner_id = self._owner_id(user)
        conversation_id = self._uuid(chat_id)

        if owner_id is None or conversation_id is None:
            return False

        normalized_title = title.strip()[:TITLE_LENGTH] or "New chat"

        with self.session_factory() as session:
            with session.begin():
                conversation = session.scalar(
                    self._active_conversation_statement(
                        owner_id,
                        conversation_id,
                    ).with_for_update()
                )

                if conversation is None:
                    return False

                conversation.title = normalized_title
                conversation.updated_at = func.now()

            return True

    def delete(self, user: str, chat_id: str) -> bool:
        owner_id = self._owner_id(user)
        conversation_id = self._uuid(chat_id)

        if owner_id is None or conversation_id is None:
            return False

        with self.session_factory() as session:
            with session.begin():
                conversation = session.scalar(
                    self._active_conversation_statement(
                        owner_id,
                        conversation_id,
                    ).with_for_update()
                )

                if conversation is None:
                    return False

                research_object = session.get(
                    ResearchObject,
                    conversation_id,
                )

                if research_object is None:
                    return False

                conversation.status = "archived"
                conversation.archived_at = func.now()

                research_object.deleted_at = func.now()
                research_object.deleted_by = owner_id

            return True

    def add_message(
        self,
        user: str,
        chat_id: str,
        role: str,
        content: str,
        status: str = "done",
        meta: dict | None = None,
    ) -> str | None:
        owner_id = self._owner_id(user)
        conversation_id = self._uuid(chat_id)

        if owner_id is None or conversation_id is None:
            return None

        db_status = _TO_DB_STATUS.get(status)

        if db_status is None:
            raise ValueError(f"Unsupported message status: {status}")

        if role not in {"system", "user", "assistant", "tool"}:
            raise ValueError(f"Unsupported message role: {role}")

        stored_content = content

        if not stored_content.strip():
            if status == "running":
                stored_content = _PENDING_CONTENT
            else:
                raise ValueError("Message content cannot be empty.")

        with self.session_factory() as session:
            with session.begin():
                conversation = session.scalar(
                    self._active_conversation_statement(
                        owner_id,
                        conversation_id,
                    ).with_for_update()
                )

                if conversation is None:
                    return None

                next_sequence = session.scalar(
                    select(
                        func.coalesce(
                            func.max(ConversationMessage.sequence_number),
                            0,
                        ) + 1
                    ).where(
                        ConversationMessage.conversation_id
                        == conversation_id,
                        ConversationMessage.owner_id == owner_id,
                    )
                )

                message = ConversationMessage(
                    owner_id=owner_id,
                    conversation_id=conversation_id,
                    sequence_number=next_sequence,
                    role=role,
                    content=stored_content,
                    status=db_status,
                    metadata_json=meta or {},
                )

                session.add(message)
                conversation.updated_at = func.now()
                session.flush()

                message_id = str(message.id)

            return message_id

    def update_message(
        self,
        message_id: str,
        content: str | None = None,
        status: str | None = None,
        meta: dict | None = None,
    ) -> None:
        parsed_id = self._uuid(message_id)

        if parsed_id is None:
            return

        db_status = None

        if status is not None:
            db_status = _TO_DB_STATUS.get(status)

            if db_status is None:
                raise ValueError(f"Unsupported message status: {status}")

        with self.session_factory() as session:
            with session.begin():
                message = session.get(ConversationMessage, parsed_id)

                if message is None:
                    return

                if content is not None:
                    if not content.strip():
                        raise ValueError("Message content cannot be empty.")
                    message.content = content

                if db_status is not None:
                    message.status = db_status

                if meta is not None:
                    message.metadata_json = meta

                conversation = session.get(
                    Conversation,
                    message.conversation_id,
                )

                if conversation is not None:
                    conversation.updated_at = func.now()

    def message_meta(self, message_id: str) -> dict:
        parsed_id = self._uuid(message_id)

        if parsed_id is None:
            return {}

        with self.session_factory() as session:
            message = session.get(ConversationMessage, parsed_id)

            return (
                message.metadata_json or {}
                if message is not None
                else {}
            )

    def is_untitled(self, user: str, chat_id: str) -> bool:
        owner_id = self._owner_id(user)
        conversation_id = self._uuid(chat_id)

        if owner_id is None or conversation_id is None:
            return False

        with self.session_factory() as session:
            conversation = session.scalar(
                self._active_conversation_statement(
                    owner_id,
                    conversation_id,
                )
            )

            return (
                conversation is not None
                and conversation.title == "New chat"
            )

    def recover_pending_messages(self) -> int:
        """Mark unfinished research messages as failed after a server restart."""
        restart_message = (
            "This research was interrupted by a server restart. "
            "Ask again to retry."
        )

        with self.session_factory() as session:
            with session.begin():
                pending_messages = session.scalars(
                    select(ConversationMessage).where(
                        ConversationMessage.status == "pending"
                    )
                ).all()

                affected_conversations = set()

                for message in pending_messages:
                    message.status = "failed"
                    message.content = restart_message
                    affected_conversations.add(message.conversation_id)

                for conversation_id in affected_conversations:
                    conversation = session.get(
                        Conversation,
                        conversation_id,
                    )

                    if conversation is not None:
                        conversation.updated_at = func.now()

                recovered_count = len(pending_messages)

            return recovered_count
