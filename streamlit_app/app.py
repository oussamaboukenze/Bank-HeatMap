import streamlit as st

st.set_page_config(page_title="Banques Maroc - Analyse", layout="wide")

st.title("Banques Maroc — Analyse des agences")
st.caption("Pages : Admin • Heatmap • Dashboard")

st.markdown("""
Utilise le menu **Pages** à gauche :
- **Admin** : ajouter / modifier / supprimer des agences
- **Heatmap** : carte + filtres ville/score
- **Dashboard** : statistiques
""")
