# Guide Technique & Pédagogique du Projet

Ce guide explique **chaque technologie utilisée dans le projet**, **son rôle exact**, et **les commandes concrètes pour la tester et la comprendre** avant votre présentation.

---

## 1. Python 3.12 & FastAPI (+ Pydantic)

- **Utilité :** Framework web moderne pour créer l'API REST d'inventaire et d'audit des images Docker.
- **Pourquoi ce choix :**
  - Validation automatique des données entrantes/sortantes grâce à **Pydantic** (`app/schemas.py`).
  - Génération automatique du contrat **OpenAPI** et de l'interface **Swagger UI** (`/docs`) sans configuration manuelle.
  - Très rapide et léger dans un conteneur Docker.
- **Démonstration & compréhension :**
  ```bash
  # Vérifier que l'API répond
  curl -s http://localhost:8000/health

  # Lister les images pré-chargées au démarrage
  curl -s http://localhost:8000/api/v1/images | python3 -m json.tool

  # Obtenir le rapport de conformité CIS détaillé d'une image
  curl -s http://localhost:8000/api/v1/images/1/compliance | python3 -m json.tool
  ```
  - **À retenir pour l'oral :** Si vous envoyez un champ invalide (ex. `size_mb: -10`), FastAPI/Pydantic rejette automatiquement la requête avec une erreur `422 Unprocessable Entity`.

---

## 2. SQLAlchemy 2.0, PostgreSQL 16 & SQLite

- **Utilité :**
  - **PostgreSQL 16 (`postgres:16-alpine`) :** Base de données relationnelle utilisée en production dans `docker-compose.yml` pour stocker les images (`docker_images`) et les scans (`security_scans`).
  - **SQLite :** Base légère en mémoire/fichier utilisée pour les tests rapides (`pytest`) et le dev local sans Docker.
  - **SQLAlchemy :** ORM Python qui permet de manipuler la base avec des objets Python (`app/models.py`) et de passer de SQLite à PostgreSQL simplement en changeant `DATABASE_URL`.
- **Démonstration & compréhension :**
  ```bash
  # Vérifier la connexion de l'API à PostgreSQL
  curl -s http://localhost:8000/ready

  # Se connecter directement dans PostgreSQL via Docker pour voir les tables
  docker exec -it audit-postgres psql -U audit_user -d docker_audit -c "\dt"
  docker exec -it audit-postgres psql -U audit_user -d docker_audit -c "SELECT id, name, tag, security_score, compliance_status FROM docker_images;"
  ```

---

## 3. Docker & Durcissement des Dockerfiles (`Dockerfile.vulnerable` vs `Dockerfile.secure`)

- **Utilité :** Empaqueter l'application et ses dépendances de manière portable et reproductible.
- **Concepts clés démontrés :**
  1. **Image de base minimale (`python:3.12-slim`)** : supprime les outils inutiles (`gcc`, `curl`, `git`...) qui augmentent la taille et le nombre de failles (CVE).
  2. **Build multi-étapes (`AS builder` → `AS runtime`)** : compile les dépendances dans une première étape puis ne copie que le nécessaire (`/opt/venv` + `app/`) dans l'image finale.
  3. **Principe du moindre privilège (`USER appuser`, UID `10001`)** : évite de tourner en `root` (si un attaquant compromet l'app, il n'a pas les droits root dans le conteneur).
  4. **`.dockerignore`** : empêche de copier `.git`, `.env`, `.venv` ou les tests dans l'image.
  5. **Aucun secret en `ENV`** : un `ENV API_ADMIN_SECRET=...` reste lisible par n'importe qui via `docker history`.
- **Démonstration & compréhension :**
  ```bash
  # Construire les deux versions pour comparer
  docker build -f Dockerfile.vulnerable -t docker-security-audit:vulnerable .
  docker build -f Dockerfile.secure -t docker-security-audit:secure .

  # 1. Comparer les tailles
  docker images docker-security-audit

  # 2. Prouver que l'image vulnérable expose le secret dans ses couches
  docker history --no-trunc docker-security-audit:vulnerable | grep -i secret

  # 3. Prouver le changement d'utilisateur (root vs non-root)
  docker run --rm docker-security-audit:vulnerable id
  docker run --rm docker-security-audit:secure id
  ```

---

## 4. Docker Compose & Sécurité Runtime

- **Utilité :** Orchestrer les 5 services (`api`, `db`, `prometheus`, `cadvisor`, `grafana`, + `locust` en option) avec une seule commande.
- **Mesures de sécurité appliquées dans `docker-compose.yml` :**
  - **Isolation réseau (`networks: backend: internal: true`)** : `audit-postgres` est sur le réseau `backend` interne ; il n'a aucun port exposé sur l'hôte et pas d'accès Internet.
  - **`read_only: true` + `tmpfs: [/tmp]`** : le système de fichiers du conteneur `audit-api` est en lecture seule (empêche un attaquant d'écrire des fichiers malveillants).
  - **`cap_drop: [ALL]`** : retire toutes les capacités noyau Linux superflues.
  - **`no-new-privileges:true`** : empêche toute élévation de privilèges.
- **Démonstration & compréhension :**
  ```bash
  # Voir les conteneurs actifs et leur état de santé (healthy)
  docker ps

  # Prouver que le système de fichiers de l'API est en lecture seule
  docker exec audit-api touch /app/test_hack
  # Résultat attendu : Read-only file system
  ```

---

## 5. Ruff (Linter) & Pytest (Tests automatisés)

- **Utilité :**
  - **Ruff :** Analyse statique ultra-rapide du code Python (détecte imports inutilisés, erreurs de style, mauvaises pratiques).
  - **Pytest :** Exécute les tests unitaires (`tests/test_compliance.py`) et les tests d'intégration API (`tests/test_api.py`) sur une base SQLite en mémoire.
- **Démonstration & compréhension :**
  ```bash
  ruff check app tests load_tests
  python -m pytest -v
  ```

---

## 6. Prometheus, cAdvisor & Grafana (Observabilité)

- **Utilité :**
  - **Prometheus (`:9090`) :** Base de données temporelle qui interroge (*scrape*) toutes les 10 secondes `/metrics` sur `audit-api` et `:8080/metrics` sur `cAdvisor`.
  - **cAdvisor (`:8080`) :** Agent Google qui mesure en temps réel le CPU, la RAM et le réseau consommés par chaque conteneur Docker.
  - **Grafana (`:3000`) :** Interface de tableaux de bord qui interroge Prometheus en **PromQL** pour afficher les courbes (requêtes/sec, latence p95, CPU/RAM des conteneurs).
- **Démonstration & compréhension :**
  ```bash
  # Voir les métriques brutes exposées par FastAPI pour Prometheus
  curl -s http://localhost:8000/metrics | head -n 25
  ```
  - Dans Grafana (`http://localhost:3000`, `admin` / `change_me_grafana_2026`), ouvrir le dashboard **Docker Security Audit - Observabilite**.

---

## 7. Locust (Tests de charge)

- **Utilité :** Simule plusieurs utilisateurs virtuels qui appellent l'API en parallèle (`load_tests/locustfile.py`) pour mesurer le débit (RPS), la latence et observer l'impact sur Grafana.
- **Démonstration & compréhension :**
  ```bash
  # Démarrer l'interface web Locust (:8089)
  docker compose --profile loadtest up -d locust
  ```
  - Ouvrir `http://localhost:8089`, lancer **15 utilisateurs** (spawn rate `3`) et observer simultanément les courbes monter dans **Grafana**.

---

## 8. Trivy & Hadolint (Sécurité des images & Dockerfiles)

- **Utilité :**
  - **Trivy :** Scanner de vulnérabilités (CVE) dans les paquets OS (Debian/Alpine) et Python (`requirements.txt`).
  - **Hadolint :** Linter spécialisé pour les `Dockerfile` qui vérifie les bonnes pratiques (ex. éviter `root`, épingler les versions, etc.).
- **Démonstration & compréhension :**
  ```bash
  # Linter les deux Dockerfiles sans rien installer (via Docker)
  docker run --rm -i hadolint/hadolint < Dockerfile.vulnerable
  docker run --rm -i hadolint/hadolint < Dockerfile.secure

  # Scanner les vulnérabilités HIGH et CRITICAL avec Trivy
  docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
    aquasec/trivy:latest image --severity HIGH,CRITICAL docker-security-audit:vulnerable

  docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
    aquasec/trivy:latest image --severity HIGH,CRITICAL docker-security-audit:secure
  ```

---

## 9. GitHub Actions & Jenkinsfile (CI/CD)

- **Utilité :** Automatiser à chaque `git push` :
  1. Le contrôle qualité (`ruff` + `pytest`).
  2. Le build de l'image Docker sécurisée.
  3. Le scan Trivy automatique : **si une CVE `CRITICAL` corrigeable est détectée (`exit-code: "1"`), le pipeline échoue** pour bloquer le déploiement d'une image vulnérable.
- **Fichiers à montrer à l'oral :**
  - `.github/workflows/ci-security.yml` (onglet **Actions** sur GitHub).
  - `Jenkinsfile` (équivalent déclaratif pour Jenkins).
