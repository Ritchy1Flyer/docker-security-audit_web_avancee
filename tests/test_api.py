"""Integration tests for Docker image and scan API endpoints."""


def test_health_and_ready(client):
    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json()["status"] == "ok"

    res_ready = client.get("/ready")
    assert res_ready.status_code == 200
    assert res_ready.json()["database"] == "connected"


def test_image_lifecycle_and_scan_impact(client):
    create_payload = {
        "name": "service-web",
        "tag": "latest",
        "base_image": "python:3.12",
        "size_mb": 950,
        "runs_as_root": True,
        "uses_multistage": False,
        "has_secrets_in_env": True,
        "signed": False,
    }
    res_create = client.post("/api/v1/images", json=create_payload)
    assert res_create.status_code == 201
    created = res_create.json()
    image_id = created["id"]
    assert created["compliance_status"] == "NON_COMPLIANT"

    # Harden the image via PATCH
    res_patch = client.patch(
        f"/api/v1/images/{image_id}",
        json={
            "tag": "1.2.0",
            "base_image": "python:3.12-slim",
            "size_mb": 145,
            "runs_as_root": False,
            "uses_multistage": True,
            "has_secrets_in_env": False,
            "signed": True,
        },
    )
    assert res_patch.status_code == 200
    assert res_patch.json()["security_score"] == 100
    assert res_patch.json()["compliance_status"] == "COMPLIANT"

    # Add a critical CVE scan -> score drops
    res_scan = client.post(
        f"/api/v1/images/{image_id}/scans",
        json={"scanner": "trivy", "critical_cves": 5, "high_cves": 2},
    )
    assert res_scan.status_code == 201

    res_report = client.get(f"/api/v1/images/{image_id}/compliance")
    assert res_report.status_code == 200
    report = res_report.json()
    assert report["security_score"] == 75
    assert report["compliance_status"] == "WARNING"

    # Delete image
    res_del = client.delete(f"/api/v1/images/{image_id}")
    assert res_del.status_code == 204
    assert client.get(f"/api/v1/images/{image_id}").status_code == 404
