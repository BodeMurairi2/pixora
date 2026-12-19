"""
Database models for users, pictures and image transformations
"""
# ORM models have no public methods, so pylint's too-few-public-methods does not apply
# pylint: disable=too-few-public-methods
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, BigInteger, DateTime, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql.functions import now


class Base(DeclarativeBase):
    """
    Base class for all models
    """


class ModelStructure(Base):
    """
    Base class model structure with id, created_at and updated_at for every table
    """
    __abstract__ = True

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=now(),
        onupdate=now(),
    )


class User(ModelStructure):
    """
    Base Model for a user
    Deleting a user deletes their pictures and transformations too
    """
    __tablename__ = "users"

    fullname: Mapped[str] = mapped_column(String(120))
    email_address: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    phone_number: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    role: Mapped[str] = mapped_column(String(50), default="user", server_default="user")
    password_hash: Mapped[str] = mapped_column(String(1000))

    pictures: Mapped[list["Picture"]] = relationship(
        back_populates="owner",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class Picture(ModelStructure):
    """
    Base Model for an uploaded picture and its metadata
    """
    __tablename__ = "pictures"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
    )
    filename: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(4000))
    file_size_bytes: Mapped[int] = mapped_column(BigInteger)
    image_format: Mapped[str] = mapped_column(String(20))
    width: Mapped[int]
    height: Mapped[int]
    image_metadata: Mapped[dict] = mapped_column("metadata", JSON, default=dict)

    owner: Mapped["User"] = relationship(back_populates="pictures")
    transformations: Mapped[list["ImageTransformation"]] = relationship(
        back_populates="picture",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class ImageTransformation(ModelStructure):
    """
    Base Model for every image transformation
    parent_transformation_id links edits into a chain (rotate then crop) to restore earlier versions
    It is empty when the edit is applied to the original picture
    """
    __tablename__ = "image_transformations"

    picture_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("pictures.id", ondelete="CASCADE"),
        index=True,
    )
    parent_transformation_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        ForeignKey("image_transformations.id", ondelete="CASCADE"),
        index=True,
    )
    service: Mapped[str] = mapped_column(String(150))
    parameters: Mapped[dict] = mapped_column(JSON, default=dict)
    file_path: Mapped[str] = mapped_column(String(4000))
    file_size_bytes: Mapped[int] = mapped_column(BigInteger)
    image_format: Mapped[str] = mapped_column(String(20))
    width: Mapped[int]
    height: Mapped[int]
    image_metadata: Mapped[dict] = mapped_column("metadata", JSON, default=dict)

    picture: Mapped["Picture"] = relationship(back_populates="transformations")
    parent_transformation: Mapped[Optional["ImageTransformation"]] = relationship(
        remote_side="ImageTransformation.id",
        back_populates="child_transformations",
    )
    child_transformations: Mapped[list["ImageTransformation"]] = relationship(
        back_populates="parent_transformation",
        passive_deletes=True,
    )
