# Banques Maroc — Streamlit + Neo4j (Admin / Heatmap / Dashboard)

## Aperçu

![Heatmap des agences](docs/captures/02-heatmap.jpg)

| Dashboard | Admin |
|---|---|
| ![Dashboard](docs/captures/03-dashboard.jpg) | ![Admin](docs/captures/04-admin.jpg) |

1 201 agences et 8 743 avis (`data/final.csv`), modélisés en graphe Neo4j : `(Agency)-[:LOCATED_IN]->(City)`.

## 0) Contenu
- Backend Flask: `backend/api.py`
- Front Streamlit: `streamlit_app/app.py` + `streamlit_app/pages/*`
- Scripts Neo4j: `scripts/*.cypher`
- Données: `data/final.csv`

## 1) Prérequis
- Python 3.10+ (idéal 3.11)
- Neo4j Desktop (ou Neo4j Aura)

## 2) Installation
### A) Environnement Python
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate
```

### B) Dépendances
```bash
pip install -r requirements.txt
```

### C) Variables d’environnement
Copie `.env.example` vers `.env` et mets ton password Neo4j.

## 3) Neo4j — Création et import
### A) Démarrer Neo4j
Neo4j Desktop -> Start DBMS.

### B) Activer APOC (Desktop)
DBMS -> Plugins -> APOC -> Install -> Restart DBMS.

### C) Exécuter le schéma
Dans Neo4j Browser, exécute `scripts/neo4j_schema.cypher`.

### D) Copier le CSV dans le dossier import de Neo4j
- Ouvre le dossier du DBMS
- Colle `final.csv` dans `import/`

### E) Importer
Dans Neo4j Browser, exécute `scripts/import_csv.cypher`.

## 4) Lancer l’API Flask
Terminal 1:
```bash
python -m backend.api
```
Test: http://127.0.0.1:5000/health

## 5) Lancer Streamlit
Terminal 2:
```bash
streamlit run streamlit_app/app.py
```

## 6) Utilisation
- Page Admin: CRUD agences
- Page Heatmap: filtres ville/score + carte colorée
- Page Dashboard: KPIs + top villes/agences + distribution
