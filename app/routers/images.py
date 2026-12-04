"""Endpoints for Docker image inventory and compliance auditing."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import DockerImage
from app.schemas import ComplianceReport, DockerImageCreate, DockerImageRead, DockerImageUpdate
from app.services.compliance import evaluate_image_compliance

router = APIRouter(prefix="/api/v1/images", tags=["Docker Images"])


def _get_image_or_404(db: Session, image_id: int) -> DockerImage:
    image = (
        db.query(DockerImage)
        .options(selectinload(DockerImage.scans))
        .filter(DockerImage.id == image_id)
        .first()
    )
    if image is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Docker image not found")
    return image


def _refresh_score(image: DockerImage) -> None:
    latest_scan = image.scans[0] if image.scans else None
    score, compliance_status, _ = evaluate_image_compliance(image, latest_scan)
    image.security_score = score
    image.compliance_status = compliance_status


@router.get("", response_model=list[DockerImageRead], summary="Lister les images Docker auditees")
def list_images(db: Session = Depends(get_db)) -> list[DockerImage]:
    return db.query(DockerImage).options(selectinload(DockerImage.scans)).order_by(DockerImage.id.desc()).all()


@router.post(
    "",
    response_model=DockerImageRead,
    status_code=status.HTTP_201_CREATED,
    summary="Enregistrer une image Docker pour audit",
)
def create_image(payload: DockerImageCreate, db: Session = Depends(get_db)) -> DockerImage:
    image = DockerImage(**payload.model_dump())
    _refresh_score(image)
    db.add(image)
    db.commit()
    db.refresh(image)
    return image


@router.get("/{image_id}", response_model=DockerImageRead, summary="Obtenir le detail d'une image")
def get_image(image_id: int, db: Session = Depends(get_db)) -> DockerImage:
    return _get_image_or_404(db, image_id)


@router.patch("/{image_id}", response_model=DockerImageRead, summary="Mettre a jour la posture d'une image")
def update_image(image_id: int, payload: DockerImageUpdate, db: Session = Depends(get_db)) -> DockerImage:
    image = _get_image_or_404(db, image_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(image, field, value)
    _refresh_score(image)
    db.commit()
    db.refresh(image)
    return image


@router.delete("/{image_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Supprimer une image")
def delete_image(image_id: int, db: Session = Depends(get_db)) -> None:
    image = _get_image_or_404(db, image_id)
    db.delete(image)
    db.commit()


@router.get(
    "/{image_id}/compliance",
    response_model=ComplianceReport,
    summary="Generer le rapport de conformite detaille",
)
def get_compliance_report(image_id: int, db: Session = Depends(get_db)) -> ComplianceReport:
    image = _get_image_or_404(db, image_id)
    latest_scan = image.scans[0] if image.scans else None
    score, compliance_status, findings = evaluate_image_compliance(image, latest_scan)
    return ComplianceReport(
        image_id=image.id,
        image_ref=f"{image.name}:{image.tag}",
        security_score=score,
        compliance_status=compliance_status,
        findings=findings,
    )
