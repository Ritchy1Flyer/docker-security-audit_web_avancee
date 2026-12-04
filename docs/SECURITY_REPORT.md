# Rapport de Sécurité — Dockerfiles & Conteneurs

Ce document regroupe les **points de contrôle de sécurité** et les **commandes exactes à exécuter vous-même** pour générer et vérifier les preuves le jour de la démonstration.

---

## 1. Commandes à exécuter pour vos tests locaux

### A. Construire les deux images (Vulnérable vs Sécurisée)

```bash
docker build -f Dockerfile.vulnerable -t docker-security-audit:vulnerable .
docker build -f Dockerfile.secure -t docker-security-audit:secure .
```

### B. Comparer la taille des images

```bash
docker images docker-security-audit
```

### C. Vérifier l'exposition de secrets dans les couches (`docker history`)

```bash
# Montre le secret API_ADMIN_SECRET en clair dans l'image vulnérable :
docker history --no-trunc docker-security-audit:vulnerable | grep -i secret

# Ne retourne rien sur l'image sécurisée :
docker history --no-trunc docker-security-audit:secure | grep -i secret
```

### D. Vérifier l'utilisateur d'exécution (Root vs Non-Root)

```bash
# Retourne uid=0(root) gid=0(root) :
docker run --rm docker-security-audit:vulnerable id

# Retourne uid=10001(appuser) gid=10001(appgroup) :
docker run --rm docker-security-audit:secure id
```

### E. Scanner les vulnérabilités (CVE) avec Trivy (via Docker, rien à installer)

```bash
# Rapport image vulnérable (sauvegardé dans un fichier texte) :
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
  aquasec/trivy:latest image --severity HIGH,CRITICAL \
  docker-security-audit:vulnerable | tee trivy-report-vulnerable.txt

# Rapport image sécurisée :
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
  aquasec/trivy:latest image --severity HIGH,CRITICAL \
  docker-security-audit:secure | tee trivy-report-secure.txt
```

### F. Linter les Dockerfiles avec Hadolint (via Docker)

```bash
docker run --rm -i hadolint/hadolint < Dockerfile.vulnerable
docker run --rm -i hadolint/hadolint < Dockerfile.secure
```

### G. Vérifier avec Docker Scout (si disponible dans Docker Desktop / CLI)

```bash
docker scout quickview docker-security-audit:vulnerable
docker scout quickview docker-security-audit:secure
docker scout compare --to docker-security-audit:vulnerable docker-security-audit:secure
```

---

## 2. Synthèse comparative (à compléter avec vos mesures réelles)

| Indicateur | `Dockerfile.vulnerable` | `Dockerfile.secure` | Amélioration |
| :--- | :--- | :--- | :--- |
| **Taille sur disque** | *Ex: ~1.02 Go* *(à relever via `docker images`)* | *Ex: ~150 Mo* | *~85 % de réduction* |
| **Utilisateur (`id`)** | `uid=0(root)` | `uid=10001(appuser)` | Moindre privilège respecté |
| **Secrets dans `ENV`** | `API_ADMIN_SECRET` visible | Aucun | Risque éliminé |
| **CVE Critiques (Trivy)** | *À relever via commande E* | *À relever via commande E* | Surface d'attaque réduite |
| **Alertes Hadolint** | Multiples (DL3002, etc.) | 0 erreur critique | Conforme bonnes pratiques |
| **Capacités Linux (`compose`)** | Par défaut | `cap_drop: ALL`, `read_only: true` | Durcissement runtime |
