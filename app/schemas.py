"""Pydantic v2 schemas for request validation and OpenAPI documentation."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SecurityScanCreate(BaseModel):
    """Payload to record a vulnerability scan for a Docker image."""

    scanner: Literal["trivy", "docker-scout", "grype", "hadolint"] = "trivy"
    critical_cves: int = Field(ge=0, default=0)
    high_cves: int = Field(ge=0, default=0)
    medium_cves: int = Field(ge=0, default=0)
    low_cves: int = Field(ge=0, default=0)
    summary: str = Field(default="", max_length=1000)


class SecurityScanRead(SecurityScanCreate):
    """Serialized vulnerability scan returned by the API."""

    id: int
    image_id: int
    scanned_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DockerImageCreate(BaseModel):
    """Payload to register a Docker image for security auditing."""

    name: str = Field(min_length=1, max_length=200, examples=["docker-security-audit"])
    tag: str = Field(min_length=1, max_length=100, examples=["secure-v1"])
    base_image: str = Field(min_length=1, max_length=200, examples=["python:3.12-slim"])
    size_mb: int = Field(gt=0, examples=[145])
    runs_as_root: bool = Field(default=False)
    uses_multistage: bool = Field(default=True)
    has_secrets_in_env: bool = Field(default=False)
    signed: bool = Field(default=False)


class DockerImageUpdate(BaseModel):
    """Partial update payload when hardening an image."""

    tag: str | None = Field(default=None, min_length=1, max_length=100)
    base_image: str | None = Field(default=None, min_length=1, max_length=200)
    size_mb: int | None = Field(default=None, gt=0)
    runs_as_root: bool | None = None
    uses_multistage: bool | None = None
    has_secrets_in_env: bool | None = None
    signed: bool | None = None


class ComplianceFinding(BaseModel):
    """Single security rule check result."""

    rule_id: str
    title: str
    passed: bool
    severity: Literal["CRITICAL", "HIGH", "MEDIUM", "LOW"]
    recommendation: str


class DockerImageRead(BaseModel):
    """Serialized Docker image with computed security posture."""

    id: int
    name: str
    tag: str
    base_image: str
    size_mb: int
    runs_as_root: bool
    uses_multistage: bool
    has_secrets_in_env: bool
    signed: bool
    security_score: int
    compliance_status: str
    created_at: datetime
    scans: list[SecurityScanRead] = []

    model_config = ConfigDict(from_attributes=True)


class ComplianceReport(BaseModel):
    """Detailed compliance audit report for a Docker image."""

    image_id: int
    image_ref: str
    security_score: int
    compliance_status: str
    findings: list[ComplianceFinding]
