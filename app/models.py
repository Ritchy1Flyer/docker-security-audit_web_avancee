"""SQLAlchemy ORM models for Docker images and security scans."""

from datetime import UTC, datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class DockerImage(Base):
    """Represents a tracked Docker image and its security posture."""

    __tablename__ = "docker_images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    tag: Mapped[str] = mapped_column(String(100), nullable=False)
    base_image: Mapped[str] = mapped_column(String(200), nullable=False)
    size_mb: Mapped[int] = mapped_column(Integer, nullable=False)
    runs_as_root: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    uses_multistage: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    has_secrets_in_env: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    signed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    security_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    compliance_status: Mapped[str] = mapped_column(String(32), default="NON_COMPLIANT", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )

    scans: Mapped[list["SecurityScan"]] = relationship(
        back_populates="image", cascade="all, delete-orphan", order_by="SecurityScan.scanned_at.desc()"
    )


class SecurityScan(Base):
    """Represents a vulnerability scan result (e.g. Trivy or Docker Scout) for an image."""

    __tablename__ = "security_scans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    image_id: Mapped[int] = mapped_column(ForeignKey("docker_images.id", ondelete="CASCADE"), nullable=False)
    scanner: Mapped[str] = mapped_column(String(50), nullable=False, default="trivy")
    critical_cves: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    high_cves: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    medium_cves: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    low_cves: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    scanned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )

    image: Mapped["DockerImage"] = relationship(back_populates="scans")
