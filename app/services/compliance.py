"""Security scoring and CIS-inspired compliance evaluation for Docker images."""

from app.models import DockerImage, SecurityScan
from app.schemas import ComplianceFinding

MINIMAL_BASE_MARKERS = ("slim", "alpine", "distroless", "scratch")


def evaluate_image_compliance(
    image: DockerImage, latest_scan: SecurityScan | None = None
) -> tuple[int, str, list[ComplianceFinding]]:
    """Compute a 0-100 security score, compliance status, and rule-by-rule findings."""
    findings: list[ComplianceFinding] = []
    score = 100

    # 1. Non-root execution
    non_root_ok = not image.runs_as_root
    if not non_root_ok:
        score -= 30
    findings.append(
        ComplianceFinding(
            rule_id="CIS-4.1",
            title="Execution en utilisateur non-root",
            passed=non_root_ok,
            severity="CRITICAL",
            recommendation="Ajouter un utilisateur dedie (USER appuser) dans le Dockerfile.",
        )
    )

    # 2. No secrets in ENV / layers
    no_secrets_ok = not image.has_secrets_in_env
    if not no_secrets_ok:
        score -= 25
    findings.append(
        ComplianceFinding(
            rule_id="CIS-4.10",
            title="Absence de secrets dans les variables ENV / couches",
            passed=no_secrets_ok,
            severity="CRITICAL",
            recommendation="Injecter les secrets au runtime (--env-file / Docker secrets), jamais dans ENV.",
        )
    )

    # 3. Pinned tag (avoid :latest)
    pinned_tag_ok = image.tag.lower() != "latest"
    if not pinned_tag_ok:
        score -= 10
    findings.append(
        ComplianceFinding(
            rule_id="IMG-01",
            title="Tag d'image explicite (pas de :latest)",
            passed=pinned_tag_ok,
            severity="MEDIUM",
            recommendation="Epingler une version precise (ex: 1.0.0 ou digest SHA256).",
        )
    )

    # 4. Minimal base image
    minimal_base_ok = any(marker in image.base_image.lower() for marker in MINIMAL_BASE_MARKERS)
    if not minimal_base_ok:
        score -= 10
    findings.append(
        ComplianceFinding(
            rule_id="IMG-02",
            title="Image de base minimale (slim, alpine ou distroless)",
            passed=minimal_base_ok,
            severity="MEDIUM",
            recommendation="Remplacer l'image complete par une variante -slim, -alpine ou distroless.",
        )
    )

    # 5. Multi-stage build
    if not image.uses_multistage:
        score -= 10
    findings.append(
        ComplianceFinding(
            rule_id="IMG-03",
            title="Utilisation du build multi-etapes (multi-stage)",
            passed=image.uses_multistage,
            severity="LOW",
            recommendation="Separer l'etape de compilation (builder) de l'image runtime finale.",
        )
    )

    # 6. Image signature
    if not image.signed:
        score -= 5
    findings.append(
        ComplianceFinding(
            rule_id="IMG-04",
            title="Signature cryptographique de l'image",
            passed=image.signed,
            severity="LOW",
            recommendation="Signer l'image avec Cosign / Docker Content Trust avant publication.",
        )
    )

    # 7. Critical CVEs from latest scan
    if latest_scan is not None:
        no_critical_cves = latest_scan.critical_cves == 0
        if not no_critical_cves:
            score -= min(25, latest_scan.critical_cves * 5)
        findings.append(
            ComplianceFinding(
                rule_id="CVE-01",
                title="Aucune vulnerabilite CRITIQUE detectee",
                passed=no_critical_cves,
                severity="HIGH",
                recommendation="Mettre a jour l'image de base et les dependances, puis re-scanner avec Trivy.",
            )
        )

    score = max(0, score)
    if score >= 80 and non_root_ok and no_secrets_ok:
        status = "COMPLIANT"
    elif score >= 50:
        status = "WARNING"
    else:
        status = "NON_COMPLIANT"

    return score, status, findings
