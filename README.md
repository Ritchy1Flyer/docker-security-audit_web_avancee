# Sécurité des images Docker & Conteneurisation vs Virtualisation

**Projet de Développement Web Avancée (M2)**  
**Binôme :** Tacko Ciss (Membre 1 — *Conteneurisation vs Virtualisation*) & Diegane Seck (Membre 2 — *Sécurité des images Docker*)

> Ce dépôt contient l'API **Docker Security Audit** (FastAPI + PostgreSQL), le comparatif de durcissement (`Dockerfile.vulnerable` vs `Dockerfile.secure`), la stack d'observabilité (Prometheus, cAdvisor, Grafana), les tests automatisés et de charge (Pytest, Locust), les pipelines CI/CD (GitHub Actions, Jenkins), les rapports d'audit réels ainsi que la présentation finale.  
> La branche `membre-1/vm-sans-docker` contient le socle applicatif isolé pour le déploiement sur VM sans Docker.

---

## Architecture du projet

![Architecture Docker Security Audit](docs/architecture.svg)

Voir les détails techniques et la source Excalidraw dans [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## 1. Démarrage rapide avec Docker Compose (recommandé)

### Prérequis
- Docker & Docker Compose v2 (`docker compose`) — ou ouverture directe dans **GitHub Codespaces** via [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json).

### Lancement de la stack complète

```bash
# 1. Cloner le dépôt
git clone https://github.com/Ritchy1Flyer/docker-security-audit_web_avancee.git
cd docker-security-audit_web_avancee

# 2. Copier les variables d'environnement
cp .env.example .env

# 3. Construire et démarrer l'API durcie, PostgreSQL, Prometheus, cAdvisor et Grafana
docker compose up -d --build

# 4. Vérifier l'état des conteneurs (audit-api et audit-postgres doivent être healthy)
docker compose ps
```

### Accès aux services

| Service | URL | Identifiants par défaut |
| :--- | :--- | :--- |
| **API FastAPI (Swagger / OpenAPI)** | `http://localhost:8000/docs` | - |
| **Grafana (Dashboard Observabilité)** | `http://localhost:3000` | `admin` / `change_me_grafana_2026` |
| **Prometheus** | `http://localhost:9090` | - |
| **cAdvisor** | `http://localhost:8080` | - |

---

## 2. Démarrage en local (sans Docker) & Tests automatisés

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

# Analyse statique et tests unitaires / d'intégration
ruff check app tests load_tests
pytest -v

# Démarrage local (SQLite par défaut)
uvicorn app.main:app --reload --port 8000
```

---

## 3. Tests de charge (Locust)

```bash
# Lancer Locust avec Docker Compose (interface web sur http://localhost:8089)
docker compose --profile loadtest up -d locust
```

Ou en mode CLI headless depuis le `.venv` :
```bash
locust -f load_tests/locustfile.py --host http://localhost:8000 --headless -u 15 -r 3 -t 30s
```

---

## 4. Résultats de l'audit de sécurité (`rapport_de_securite/`)

Les scans exécutés sur les deux images (`Dockerfile.vulnerable` vs `Dockerfile.secure`) sont archivés dans [rapport_de_securite/](rapport_de_securite/) et documentés dans [docs/SECURITY_REPORT.md](docs/SECURITY_REPORT.md) :

| Contrôle | `Dockerfile.vulnerable` | `Dockerfile.secure` | Rapport archivé |
| :--- | :--- | :--- | :--- |
| **Hadolint** | Alerte `DL3064` (secret en `ENV`) | 0 alerte de secret ni `root` | [hadolint-vulnerable.txt](rapport_de_securite/hadolint-vulnerable.txt) / [hadolint-secure.txt](rapport_de_securite/hadolint-secure.txt) |
| **Trivy (CVE OS)** | **401** (`395 HIGH`, **6 CRITICAL**) | **54** (`54 HIGH`, **0 CRITICAL**) | [trivy-vulnerable.txt](rapport_de_securite/trivy-vulnerable.txt) / [trivy-secure.txt](rapport_de_securite/trivy-secure.txt) |
| **Secret exposé** | `API_ADMIN_SECRET` lisible via `docker history` | Aucun secret dans les couches | [secret-vulnerable.txt](rapport_de_securite/secret-vulnerable.txt) |
| **Ruff & Pytest** | - | `All checks passed!` / `4 passed` | [ruff-report.txt](rapport_de_securite/ruff-report.txt) / [pytest-report.txt](rapport_de_securite/pytest-report.txt) |

---

## 5. Livrables du dépôt

| Livrable | Emplacement |
| :--- | :--- |
| **Présentation finale (15 diapositives)** | [docs/Presentation_Complete_Docker_VM.pptx](docs/Presentation_Complete_Docker_VM.pptx) |
| **Code source API FastAPI** | [app/](app/) |
| **Dockerfiles & Compose durci** | [Dockerfile.vulnerable](Dockerfile.vulnerable), [Dockerfile.secure](Dockerfile.secure), [docker-compose.yml](docker-compose.yml) |
| **Contrat OpenAPI 3.1** | [docs/openapi.yaml](docs/openapi.yaml) |
| **Backlog & User Stories** | [docs/BACKLOG.md](docs/BACKLOG.md) |
| **Architecture & Excalidraw** | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/architecture.excalidraw](docs/architecture.excalidraw) |
| **Tests automatisés & charge** | [tests/](tests/), [load_tests/locustfile.py](load_tests/locustfile.py) |
| **Observabilité (Prometheus / Grafana)** | [monitoring/](monitoring/) |
| **Pipelines CI/CD** | [.github/workflows/ci-security.yml](.github/workflows/ci-security.yml), [Jenkinsfile](Jenkinsfile) |
| **Rapports de sécurité & Guide** | [rapport_de_securite/](rapport_de_securite/), [docs/SECURITY_REPORT.md](docs/SECURITY_REPORT.md), [docs/TECH_GUIDE.md](docs/TECH_GUIDE.md), [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) |
