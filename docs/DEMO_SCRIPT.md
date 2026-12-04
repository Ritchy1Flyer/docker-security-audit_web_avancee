# Conducteur de Démonstration (15 à 20 minutes) — Membre 2

**Sujet :** Sécurité des images Docker (et articulation avec la conteneurisation vs virtualisation)

---

## Minutage conseillé

| Temps | Séquence | Objectif |
| :--- | :--- | :--- |
| **00:00 – 03:00** | **1. Transition & Surface d'attaque** | Rappeler que les conteneurs partagent le noyau hôte (lien avec Membre 1), donc une image mal configurée expose directement l'hôte. |
| **03:00 – 07:00** | **2. Analyse du `Dockerfile.vulnerable` (Avant)** | Montrer les 4 erreurs classiques : image lourde (`python:3.12`), secret dans `ENV`, pas de `.dockerignore`, exécution en `root`. |
| **07:00 – 11:00** | **3. Durcissement avec `Dockerfile.secure` (Après)** | Expliquer le *multi-stage build*, `python:3.12-slim`, `USER appuser (10001)`, `HEALTHCHECK`, puis comparer en live (`docker images`, `docker history`, `id`, `Trivy`). |
| **11:00 – 15:00** | **4. Stack complète & API (`docker compose up`)** | Montrer `docker-compose.yml` (réseau `backend` interne pour Postgres, `read_only: true`, `cap_drop: ALL`). Ouvrir Swagger (`http://localhost:8000/docs`) et tester `GET /api/v1/images` et `GET /api/v1/images/1/compliance`. |
| **15:00 – 18:00** | **5. Charge & Observabilité (Locust + Grafana)** | Lancer un petit test de charge Locust (`http://localhost:8089`) et montrer en direct les courbes RPS, latence p95 et CPU/RAM conteneurs dans Grafana (`http://localhost:3000`). |
| **18:00 – 20:00** | **6. CI/CD & Conclusion** | Montrer `.github/workflows/ci-security.yml` (automatisation `pytest` + `Trivy` qui bloque les CVE `CRITICAL`) et conclure. |

---

## Checklist avant de passer à l'oral

1. **Pré-construire les images** avant la soutenance (`docker build` déjà fait et mis en cache).
2. **Démarrer la stack** 2 minutes avant : `docker compose --profile loadtest up -d`.
3. **Onglets navigateur ouverts :**
   - Swagger UI : `http://localhost:8000/docs`
   - Grafana : `http://localhost:3000` (identifiants `.env`, défaut `admin` / `change_me_grafana_2026`)
   - Locust : `http://localhost:8089`
4. **Plan B :** Avoir les fichiers `trivy-report-vulnerable.txt` et `trivy-report-secure.txt` déjà générés au cas où le réseau de la salle serait coupé.
