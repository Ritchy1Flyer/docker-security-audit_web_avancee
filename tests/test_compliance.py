"""Unit tests for the compliance scoring engine."""

from app.models import DockerImage, SecurityScan
from app.services.compliance import evaluate_image_compliance


def test_secure_image_is_compliant():
    image = DockerImage(
        name="api",
        tag="1.0.0",
        base_image="python:3.12-slim",
        size_mb=140,
        runs_as_root=False,
        uses_multistage=True,
        has_secrets_in_env=False,
        signed=True,
    )
    scan = SecurityScan(scanner="trivy", critical_cves=0, high_cves=0, medium_cves=2, low_cves=5)
    score, status, findings = evaluate_image_compliance(image, scan)

    assert score == 100
    assert status == "COMPLIANT"
    assert all(f.passed for f in findings)


def test_root_and_secrets_make_image_non_compliant():
    image = DockerImage(
        name="api",
        tag="latest",
        base_image="python:3.12",
        size_mb=980,
        runs_as_root=True,
        uses_multistage=False,
        has_secrets_in_env=True,
        signed=False,
    )
    scan = SecurityScan(scanner="trivy", critical_cves=3, high_cves=10)
    score, status, _ = evaluate_image_compliance(image, scan)

    assert score < 50
    assert status == "NON_COMPLIANT"
