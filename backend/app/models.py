from typing import Optional, List
from sqlalchemy import BigInteger, DateTime, Enum, Float, ForeignKey, Text, VARCHAR, func
from sqlalchemy.orm import relationship, Mapped, mapped_column
from .db import Base

LabelEnum = Enum("Billing Issue", "Technical Support", "Feedback", "Other", name="label_enum")
MethodEnum = Enum("ml", "manual", name="method_enum")

class Email(Base):
    __tablename__ = "emails"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    sender: Mapped[Optional[str]] = mapped_column(VARCHAR(255), nullable=True)
    subject: Mapped[str] = mapped_column(Text, nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    received_at: Mapped[Optional[str]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[Optional[str]] = mapped_column(DateTime, onupdate=func.now(), nullable=True)

    classifications: Mapped[List["Classification"]] = relationship(
        "Classification", back_populates="email", cascade="all, delete-orphan"
    )

class Classification(Base):
    __tablename__ = "classifications"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    email_id: Mapped[int] = mapped_column(ForeignKey("emails.id", ondelete="CASCADE"), nullable=False, index=True)
    label: Mapped[str] = mapped_column(LabelEnum, nullable=False)
    confidence: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    method: Mapped[str] = mapped_column(MethodEnum, nullable=False, server_default="ml")
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    email: Mapped[Email] = relationship("Email", back_populates="classifications")