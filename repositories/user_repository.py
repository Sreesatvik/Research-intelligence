
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from auth.users import EmailTaken, NO_PASSWORD, User
from db.session import SessionLocal
from models.user import User as UserModel


class UserRepository:
    """PostgreSQL-backed user repository.

    Keeps the same interface as the existing SQLite UserStore so the
    Auth service can use either implementation.
    """

    def __init__(self, session_factory=SessionLocal):
        self.session_factory = session_factory

    @staticmethod
    def _to_user(model: UserModel) -> User:
        return User(
            id=model.id,
            email=model.email,
            password_hash=model.password_hash or NO_PASSWORD,
            google_sub=model.google_sub,
        )

    def create(
        self,
        email: str,
        password_hash: str,
        google_sub: str | None = None,
    ) -> User:
        normalized_email = email.strip().lower()

        try:
            with self.session_factory() as session:
                with session.begin():
                    model = UserModel(
                        email=normalized_email,
                        password_hash=password_hash,
                        google_sub=google_sub,
                    )
                    session.add(model)
                    session.flush()

                    return self._to_user(model)

        except IntegrityError as exc:
            raise EmailTaken("Email or Google account already exists") from exc

    def by_email(self, email: str) -> User | None:
        normalized_email = email.strip().lower()

        with self.session_factory() as session:
            statement = select(UserModel).where(
                UserModel.email == normalized_email
            )
            model = session.scalar(statement)

            if model is None:
                return None

            return self._to_user(model)

    def by_google_sub(self, google_sub: str) -> User | None:
        with self.session_factory() as session:
            statement = select(UserModel).where(
                UserModel.google_sub == google_sub
            )
            model = session.scalar(statement)

            if model is None:
                return None

            return self._to_user(model)

    def link_google(self, user_id: int, google_sub: str) -> None:
        try:
            with self.session_factory() as session:
                with session.begin():
                    statement = (
                        update(UserModel)
                        .where(UserModel.id == user_id)
                        .values(
                            google_sub=google_sub,
                            password_hash=NO_PASSWORD,
                        )
                    )
                    session.execute(statement)

        except IntegrityError as exc:
            raise EmailTaken("Google account is already linked") from exc
