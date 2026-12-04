# Product Backlog & User Stories

**Projet :** Docker Security Audit API  
**Rôle :** Membre 2 — Sécurité des images Docker (Sujet 1)

---

## Epics

1. **EPIC-1 : Inventaire et audit de conformité des images Docker**
2. **EPIC-2 : Durcissement des conteneurs (Dockerfiles & Compose)**
3. **EPIC-3 : Automatisation CI/CD, observabilité et tests de charge**

---

## User Stories

| ID | Epic | User Story | Critères d'acceptation | Priorité |
| :--- | :--- | :--- | :--- | :--- |
| **US-01** | EPIC-1 | En tant qu'ingénieur DevSecOps, je veux enregistrer une image Docker via l'API afin de suivre sa posture de sécurité. | `POST /api/v1/images` retourne `201`, calcule le `security_score` (0–100) et le statut (`COMPLIANT`, `WARNING`, `NON_COMPLIANT`). | Haute |
| **US-02** | EPIC-1 | En tant qu'auditeur, je veux consulter un rapport de conformité détaillé par règle CIS afin d'identifier les actions correctives. | `GET /api/v1/images/{id}/compliance` liste chaque règle (`CIS-4.1`, `CIS-4.10`, `IMG-01`..`IMG-04`, `CVE-01`) avec son statut et sa recommandation. | Haute |
| **US-03** | EPIC-1 | En tant que pipeline CI, je veux soumettre les résultats d'un scan Trivy/Scout à l'API afin de recalculer automatiquement le score de l'image. | `POST /api/v1/images/{id}/scans` enregistre les CVE (`critical`, `high`, `medium`, `low`) et met à jour le score de l'image. | Haute |
| **US-04** | EPIC-2 | En tant que développeur, je veux comparer un `Dockerfile.vulnerable` et un `Dockerfile.secure` afin de démontrer l'impact du durcissement. | `Dockerfile.secure` utilise un build multi-étapes vers `python:3.12-slim`, un `USER` non-root (`10001`), `.dockerignore` et aucun secret en `ENV`. | Haute |
| **US-05** | EPIC-2 | En tant qu'administrateur système, je veux isoler la base PostgreSQL sur un réseau Docker interne afin d'empêcher tout accès externe direct. | Dans `docker-compose.yml`, `db` est uniquement sur le réseau `backend` (`internal: true`), et `api` tourne avec `read_only: true` et `cap_drop: [ALL]`. | Moyenne |
| **US-06** | EPIC-3 | En tant que responsable qualité, je veux exécuter des tests automatisés et un scan Trivy à chaque `git push` afin de bloquer les images critiques. | Le workflow `.github/workflows/ci-security.yml` exécute `ruff`, `pytest` et échoue si `Trivy` détecte une CVE `CRITICAL` corrigeable. | Haute |
| **US-07** | EPIC-3 | En tant que SRE, je veux visualiser la latence HTTP et la consommation CPU/RAM des conteneurs dans Grafana afin de valider la tenue en charge. | Prometheus collecte `/metrics` et cAdvisor ; Grafana affiche le dashboard pré-provisionné sous charge Locust. | Moyenne |
