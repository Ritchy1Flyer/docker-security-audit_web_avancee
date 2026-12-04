"""Locust load testing script for Docker Security Audit API."""

import random

from locust import HttpUser, between, task


class AuditApiUser(HttpUser):
    """Simulates realistic read/write traffic against the audit API."""

    wait_time = between(0.5, 2.0)

    @task(4)
    def list_images(self):
        self.client.get("/api/v1/images", name="GET /api/v1/images")

    @task(2)
    def check_health(self):
        self.client.get("/health", name="GET /health")

    @task(2)
    def check_compliance(self):
        image_id = random.choice([1, 2])
        self.client.get(
            f"/api/v1/images/{image_id}/compliance",
            name="GET /api/v1/images/{id}/compliance",
        )

    @task(1)
    def register_and_cleanup_image(self):
        payload = {
            "name": "loadtest-svc",
            "tag": "1.0.0",
            "base_image": "python:3.12-slim",
            "size_mb": 150,
            "runs_as_root": False,
            "uses_multistage": True,
            "has_secrets_in_env": False,
            "signed": True,
        }
        res = self.client.post("/api/v1/images", json=payload, name="POST /api/v1/images")
        if res.status_code == 201:
            img_id = res.json()["id"]
            self.client.delete(f"/api/v1/images/{img_id}", name="DELETE /api/v1/images/{id}")
