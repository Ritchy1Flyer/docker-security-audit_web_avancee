# Docker Security Audit API — Déploiement VM (Membre 1)

Branche dédiée au **Membre 1** (**Conteneurisation vs Virtualisation**) : déploiement direct de l'application sur une **Machine Virtuelle (VM)**, **sans Docker**, afin de comparer objectivement les ressources, le temps de démarrage et l'isolation face au conteneur du Membre 2.

---

## Démarrage depuis zéro sur une VM (Linux / Ubuntu)

```bash
# 1. Cloner cette branche sur la VM
git clone -b membre-1/vm-sans-docker <URL_DU_REPO>
cd docker-security-audit

# 2. Créer et activer l'environnement virtuel Python
python3 -m venv .venv
source .venv/bin/activate

# 3. Installer uniquement les dépendances applicatives (SQLite utilisé par défaut)
pip install -r requirements.txt

# 4. Lancer l'API FastAPI directement sur la VM
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Accéder à l'API :
- Swagger UI : `http://<IP-DE-LA-VM>:8000/docs`
- Healthcheck : `http://<IP-DE-LA-VM>:8000/health`

---

## Commandes de comparaison pour la démonstration (VM vs Conteneur)

```bash
# Mémoire totale consommée par l'OS invité de la VM
free -h

# Espace disque occupé par la VM / le système
df -h

# Noyau Linux de la VM
uname -r

# Processus Uvicorn tournant directement sur l'OS de la VM
ps aux | grep uvicorn
```
