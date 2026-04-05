# Projet SQL 4A — MongoDB + Neo4j + Streamlit

## Prérequis

- Python 3.10+
- Docker
- MongoDB installé localement (ou via Docker)

---

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Configurer le fichier `.env` à la racine :

```env
MONGO_URI=mongodb://localhost:27017/
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=measurements-lack-nerves
```

---

## Lancement

### Terminal 1 — MongoDB

```bash
mongod --dbpath /data/db
```

> Sur Windows/WSL, créer le dossier si besoin : `sudo mkdir -p /data/db`

### Terminal 2 — Neo4j (Docker)

```bash
docker run -d --name neo4j \
  -p 7687:7687 -p 7474:7474 \
  -e NEO4J_AUTH=neo4j/measurements-lack-nerves \
  neo4j:latest
```

Vérifier que le container tourne :

```bash
docker ps
```

Interface web Neo4j disponible sur : http://localhost:7474

### Terminal 3 — Import des données MongoDB → Neo4j

> A faire une seule fois après le premier lancement de Neo4j.

```bash
source .venv/bin/activate
python3 import_to_neo4j.py
```

### Terminal 4 — Lancer l'application Streamlit

```bash
source .venv/bin/activate
streamlit run app.py
```

L'application est accessible sur : http://localhost:8501

---

## Arrêter les services

```bash
# Stopper Neo4j
docker stop neo4j

# Relancer Neo4j (sans recréer le container)
docker start neo4j
```
