# Docker Security Audit API

Projet de démonstration et d'audit de sécurité des images Docker (FastAPI, PostgreSQL, Prometheus, Grafana, cAdvisor, Locust, CI/CD GitHub Actions & Jenkins).

---

## 1. Démarrage rapide depuis zéro (sans Docker, pour développement & tests)

### Prérequis
- Python 3.12+
- `git`
- Docker & Docker Compose v2 (`docker compose`) pour la stack complète

### Installation locale

```bash
# 1. Cloner ou entrer dans le dossier du projet
cd docker-security-audit

# 2. Créer et activer l'environnement virtuel Python
python3 -m venv .venv
source .venv/bin/activate

# 3. Installer les dépendances (app + tests + lint + locust)
pip install -r requirements-dev.txt

# 4. Lancer les tests automatisés et le linter
ruff check app tests load_tests
pytest -v

# 5. Démarrer l'API en local (SQLite par défaut)
uvicorn app.main:app --reload --port 8000
```

Accéder à la documentation interactive (OpenAPI / Swagger) :
- Swagger UI : [http://localhost:8000/docs](http://localhost:8000/docs)
- OpenAPI JSON : [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json)
- Métriques Prometheus : [http://localhost:8000/metrics](http://localhost:8000/metrics)

---

## 2. Démarrage complet avec Docker Compose (API + PostgreSQL + Observabilité)

```bash
# 1. Copier le fichier d'environnement
cp .env.example .env

# 2. Construire et démarrer l'API durcie, PostgreSQL, Prometheus, cAdvisor et Grafana
docker compose up -d --build

# 3. Vérifier l'état des conteneurs
docker compose ps
```

### Accès aux services
| Service | URL | Identifiants par défaut |
| :--- | :--- | :--- |
| **API FastAPI (Swagger)** | `http://localhost:8000/docs` | — |
| **Grafana (Dashboard)** | `http://localhost:3000` | `admin` / `change_me_grafana_2026` |
| **Prometheus** | `http://localhost:9090` | — |
| **cAdvisor** | `http://localhost:8080` | — |

---

## 3. Lancer les tests de charge (Locust)

Avec Docker Compose (profil `loadtest`) :

```bash
docker compose --profile loadtest up -d locust
```

Puis ouvrir [http://localhost:8089](http://localhost:8089), configurer par exemple `10` utilisateurs et `2` spawn rate, et observer les métriques en direct dans Grafana.

Ou en ligne de commande (mode headless) depuis votre `.venv` :

```bash
locust -f load_tests/locustfile.py --host http://localhost:8000 --headless -u 15 -r 3 -t 30s
```

---

## 4. Tests de sécurité (à exécuter vous-même)

Consultez le guide détaillé dans [docs/SECURITY_REPORT.md](docs/SECURITY_REPORT.md) contenant toutes les commandes prêtes à l'emploi (`docker build`, `docker history`, `docker run ... id`, `Trivy`, `Hadolint`, `Docker Scout`).

---

## 5. Structure & Livrables du dépôt

- `app/` : Code source FastAPI, modèles SQLAlchemy, moteur de conformité CIS
- `tests/` : Tests unitaires et d'intégration (`pytest`)
- `load_tests/` : Script de test de charge (`locustfile.py`)
- `Dockerfile.vulnerable` & `Dockerfile.secure` : Comparatif avant/après durcissement
- `docker-compose.yml` : Stack complète avec réseau `backend` interne et conteneur durci
- `monitoring/` : Configuration Prometheus + Dashboard Grafana pré-provisionné
- `.github/workflows/ci-security.yml` & `Jenkinsfile` : Pipelines CI/CD avec scan Trivy
- `docs/BACKLOG.md` : Backlog produit et User Stories
- `docs/ARCHITECTURE.md` : Schéma d'architecture Mermaid et choix de sécurité
- `docs/openapi.yaml` & `docs/openapi.json` : Contrat OpenAPI 3.1
- `docs/SECURITY_REPORT.md` : Rapport de sécurité et commandes de vérification
- `docs/DEMO_SCRIPT.md` : Conducteur de démonstration (15–20 min)

---

## 6. Publier sur GitHub

```bash
git init
git add .
git commit -m "feat: initial Docker Security Audit project with CI/CD and observability"
git branch -M main
git remote add origin https://github.com/<votre-utilisateur>/docker-security-audit.git
git push -u origin main
```
