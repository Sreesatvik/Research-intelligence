
import uuid

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base


class ResearchDomain(Base):
    __tablename__ = "research_domains"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    object_type_code: Mapped[str] = mapped_column(
        String(60), nullable=False, server_default=text("'research_domain'")
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'active'")
    )
    icon: Mapped[str | None] = mapped_column(String(100))

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_domains_research_object",
        ),
        UniqueConstraint("id", "owner_id", name="uq_domains_id_owner"),
        CheckConstraint(
            "object_type_code = 'research_domain'",
            name="ck_domains_object_type",
        ),
        CheckConstraint(
            "status IN ('active', 'inactive', 'archived')",
            name="ck_domains_status",
        ),
        Index(
            "uq_domains_name",
            "owner_id",
            text("lower(name)"),
            unique=True,
        ),
        Index("ix_domains_owner_status", "owner_id", "status"),
    )


class ResearchProject(Base):
    __tablename__ = "research_projects"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    object_type_code: Mapped[str] = mapped_column(
        String(60), nullable=False, server_default=text("'research_project'")
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    research_objective: Mapped[str | None] = mapped_column(Text)

    status: Mapped[str] = mapped_column(
        String(30), nullable=False, server_default=text("'planning'")
    )
    start_date: Mapped[Date | None] = mapped_column(Date)
    target_date: Mapped[Date | None] = mapped_column(Date)
    completed_at: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True)
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["id", "owner_id", "object_type_code"],
            [
                "research_objects.id",
                "research_objects.owner_id",
                "research_objects.object_type_code",
            ],
            name="fk_projects_research_object",
        ),
        UniqueConstraint("id", "owner_id", name="uq_projects_id_owner"),
        CheckConstraint(
            "object_type_code = 'research_project'",
            name="ck_projects_object_type",
        ),
        CheckConstraint(
            "status IN ('planning', 'active', 'paused', 'completed', 'archived')",
            name="ck_projects_status",
        ),
        CheckConstraint(
            "target_date IS NULL OR start_date IS NULL "
            "OR target_date >= start_date",
            name="ck_projects_target_date",
        ),
        Index(
            "uq_projects_name",
            "owner_id",
            text("lower(name)"),
            unique=True,
        ),
        Index(
            "ix_projects_owner_status",
            "owner_id",
            "status",
            text("updated_at DESC"),
        ),
    )


class DomainProject(Base):
    __tablename__ = "domain_projects"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, default=uuid.uuid4
    )
    owner_id: Mapped[int] = mapped_column(BigInteger, nullable=False)

    domain_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    project_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)

    created_by: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("users.id")
    )
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    deleted_at: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True)
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["domain_id", "owner_id"],
            ["research_domains.id", "research_domains.owner_id"],
            name="fk_domain_projects_domain",
        ),
        ForeignKeyConstraint(
            ["project_id", "owner_id"],
            ["research_projects.id", "research_projects.owner_id"],
            name="fk_domain_projects_project",
        ),
        Index(
            "uq_domain_projects_active",
            "domain_id",
            "project_id",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
        Index(
            "ix_domain_projects_project",
            "owner_id",
            "project_id",
            postgresql_where=text("deleted_at IS NULL"),
        ),
        Index(
            "ix_domain_projects_domain",
            "owner_id",
            "domain_id",
            postgresql_where=text("deleted_at IS NULL"),
        ),
    )
