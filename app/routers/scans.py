"""Endpoints for recording and querying vulnerability scans."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import SecurityScan
from app.routers.images import _get_image_or_404, _refresh_score
from app.schemas import SecurityScanCreate, SecurityScanRead

router = APIRouter(prefix="/api/v1/images/{image_id}/scans", tags=["Security Scans"])


@router.post(
    "",
    response_model=SecurityScanRead,
    status_code=status.HTTP_201_CREATED,
    summary="Enregistrer un scan de vulnerabilites (Trivy / Docker Scout)",
)
def create_scan(image_id: int, payload: SecurityScanCreate, db: Session = Depends(get_db)) -> SecurityScan:
    image = _get_image_or_404(db, image_id)
    scan = SecurityScan(image_id=image.id, **payload.model_dump())
    db.add(scan)
    db.flush()
    db.refresh(image)
    _refresh_score(image)
    db.commit()
    db.refresh(scan)
    return scan


@router.get("", response_model=list[SecurityScanRead], summary="Lister les scans d'une image")
def list_scans(image_id: int, db: Session = Depends(get_db)) -> list[SecurityScan]:
    image = _get_image_or_404(db, image_id)
    return image.scans
