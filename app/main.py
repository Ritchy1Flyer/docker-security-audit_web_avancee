"""FastAPI application entrypoint with health checks, OpenAPI, and Prometheus metrics."""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Base, SessionLocal, engine, get_db
from app.models import DockerImage, SecurityScan
from app.routers import images, scans
from app.services.compliance import evaluate_image_compliance


def _seed_initial_data() -> None:
    """Populate two contrasting images (vulnerable vs hardened) if database is empty."""
    with SessionLocal() as db:
        if db.query(DockerImage).count() > 0:
            return

        vulnerable = DockerImage(
            name="demo-api",
            tag="latest",
            base_image="python:3.12",
            size_mb=1020,
            runs_as_root=True,
            uses_multistage=False,
            has_secrets_in_env=True,
            signed=False,
        )
        vuln_scan = SecurityScan(
            scanner="trivy",
            critical_cves=4,
            high_cves=18,
            medium_cves=42,
            low_cves=95,
            summary="Image complete avec gcc/curl/pip et execution root.",
        )
        vulnerable.scans.append(vuln_scan)
        score, status_val, _ = evaluate_image_compliance(vulnerable, vuln_scan)
        vulnerable.security_score = score
        vulnerable.compliance_status = status_val

        secure = DockerImage(
            name="demo-api",
            tag="1.0.0-secure",
            base_image="python:3.12-slim",
            size_mb=148,
            runs_as_root=False,
            uses_multistage=True,
            has_secrets_in_env=False,
            signed=True,
        )
        sec_scan = SecurityScan(
            scanner="trivy",
            critical_cves=0,
            high_cves=1,
            medium_cves=3,
            low_cves=12,
            summary="Image multi-stage slim, utilisateur non-root, sans secrets.",
        )
        secure.scans.append(sec_scan)
        score_s, status_s, _ = evaluate_image_compliance(secure, sec_scan)
        secure.security_score = score_s
        secure.compliance_status = status_s

        db.add_all([vulnerable, secure])
        db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    if settings.seed_sample_data:
        _seed_initial_data()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "API REST d'inventaire et d'audit de securite des images Docker "
        "(comparaison d'images vulnerables vs durcies, scores CIS et suivi CVE)."
    ),
    lifespan=lifespan,
)

app.include_router(images.router)
app.include_router(scans.router)

Instrumentator(excluded_handlers=["/metrics", "/health"]).instrument(app).expose(
    app, include_in_schema=False
)


@app.get("/health", tags=["Operations"], summary="Verification de l'etat du service")
def health_check() -> dict[str, str]:
    return {"status": "ok", "environment": settings.app_env}


@app.get("/ready", tags=["Operations"], summary="Verification de la disponibilite base de donnees")
def readiness_check(db: Session = Depends(get_db)) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ready", "database": "connected"}
