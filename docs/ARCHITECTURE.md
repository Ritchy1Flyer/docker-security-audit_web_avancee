# Architecture du Projet

## 1. Vue d'ensemble (Docker Compose & Isolation Réseau)

L'architecture sépare strictement les flux exposés (**réseau `frontend`**) des flux sensibles vers la base de données (**réseau `backend` interne**, sans accès Internet ni exposition de port hôte).

### Schéma visuel

![Architecture Docker Security Audit](architecture.svg)

*Fichier source éditable Excalidraw : [architecture.excalidraw](architecture.excalidraw) (ouvrable sur [excalidraw.com](https://excalidraw.com) ou via l'extension Excalidraw de VS Code).*

### Diagramme Mermaid

```mermaid
flowchart LR
    Client["Client / Swagger / Locust"] -->|HTTP :8000| API["audit-api (FastAPI)\nnon-root UID 10001\nread_only + cap_drop ALL"]
    API -->|Réseau backend (internal: true)| DB[("audit-postgres\nPostgreSQL 16 Alpine")]
    Prom["Prometheus :9090"] -->|Scrape /metrics| API
    Prom -->|Scrape :8080| cAdv["cAdvisor :8080\n(Métriques conteneurs)"]
    Graf["Grafana :3000"] -->|PromQL| Prom
```

<details>
<summary>Code Excalidraw (JSON) — Cliquer pour afficher / copier</summary>

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "https://excalidraw.com",
  "elements": [
    {
      "id": "zone-frontend",
      "type": "rectangle",
      "x": 270,
      "y": 20,
      "width": 610,
      "height": 440,
      "strokeColor": "#1971c2",
      "backgroundColor": "transparent",
      "strokeStyle": "dashed"
    },
    {
      "id": "zone-backend",
      "type": "rectangle",
      "x": 620,
      "y": 145,
      "width": 245,
      "height": 150,
      "strokeColor": "#e8590c",
      "backgroundColor": "#fff4e6",
      "strokeStyle": "dashed"
    },
    {
      "id": "box-client",
      "type": "rectangle",
      "x": 20,
      "y": 180,
      "width": 170,
      "height": 85,
      "backgroundColor": "#a5d8ff"
    },
    {
      "id": "box-api",
      "type": "rectangle",
      "x": 300,
      "y": 165,
      "width": 230,
      "height": 115,
      "backgroundColor": "#b2f2bb"
    },
    {
      "id": "box-db",
      "type": "rectangle",
      "x": 640,
      "y": 185,
      "width": 205,
      "height": 85,
      "backgroundColor": "#ffd8a8"
    },
    {
      "id": "box-cadvisor",
      "type": "rectangle",
      "x": 325,
      "y": 355,
      "width": 180,
      "height": 80,
      "backgroundColor": "#ffec99"
    },
    {
      "id": "box-prom",
      "type": "rectangle",
      "x": 640,
      "y": 355,
      "width": 205,
      "height": 80,
      "backgroundColor": "#d0bfff"
    },
    {
      "id": "box-grafana",
      "type": "rectangle",
      "x": 325,
      "y": 48,
      "width": 180,
      "height": 75,
      "backgroundColor": "#ffc9c9"
    }
  ],
  "appState": {
    "gridSize": 20,
    "viewBackgroundColor": "#ffffff"
  }
}
```

*(Pour le schéma complet avec tous les textes et flèches, utilisez directement le fichier [architecture.excalidraw](architecture.excalidraw).)*

</details>

## 2. Comparaison des deux Dockerfiles (Avant / Après)

| Critère | `Dockerfile.vulnerable` | `Dockerfile.secure` |
| :--- | :--- | :--- |
| **Image de base** | `python:3.12` (Debian complète, ~1 Go) | `python:3.12-slim` (minimale, ~150 Mo) |
| **Build multi-étapes** | Non (compilateurs & outils conservés) | Oui (`builder` → `runtime` avec `/opt/venv`) |
| **Utilisateur** | `root` (UID 0) | `appuser` (UID 10001, `/usr/sbin/nologin`) |
| **Secrets** | `API_ADMIN_SECRET` en clair dans `ENV` | Aucun secret dans l'image (injectés au runtime) |
| **Contexte de build** | Tout copié (`COPY . .` sans filtrage) | Filtré via `.dockerignore` (code `app/` uniquement) |
| **Healthcheck** | Absent | Natif sur `GET /health` |
| **Durcissement runtime** | Défaut Docker | `read_only: true`, `cap_drop: ALL`, `no-new-privileges` |
