import os
import uuid
import requests
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

# ✅ Première commande Streamlit
st.set_page_config(page_title="Admin — Gestion des agences", layout="wide")

load_dotenv()
API = f"http://{os.getenv('FLASK_HOST','127.0.0.1')}:{os.getenv('FLASK_PORT','5000')}"

st.title("Admin — Gestion des agences")

# ---------------- Helpers ----------------
def api_get_agencies():
    return requests.get(f"{API}/agencies", params={"limit": 50000}, timeout=30).json()

def refresh():
    st.cache_data.clear()
    st.rerun()

@st.cache_data(ttl=10)
def load_table():
    agencies = api_get_agencies()
    df = pd.DataFrame(agencies)

    # ✅ sécuriser agency_id + dédupliquer (évite ton erreur)
    if "agency_id" not in df.columns:
        return pd.DataFrame()

    df["agency_id"] = df["agency_id"].astype(str).str.strip()
    df = df[df["agency_id"] != ""].copy()
    df = df.drop_duplicates(subset=["agency_id"], keep="last").copy()

    # ajouter colonne suppression dans la table
    if "Supprimer" not in df.columns:
        df.insert(0, "Supprimer", False)

    return df

# ---------------- Add (button at top) ----------------
with st.expander("➕ Ajouter une agence", expanded=False):
    c1, c2, c3 = st.columns(3)

    name = c1.text_input("Nom")
    city = c2.text_input("Ville")
    address = c3.text_input("Adresse")

    c4, c5, c6, c7 = st.columns(4)
    latitude = c4.number_input("Latitude", value=0.0, format="%.6f")
    longitude = c5.number_input("Longitude", value=0.0, format="%.6f")
    final_score = c6.number_input("final_score", value=0.0, format="%.6f")
    avg_stars = c7.number_input("avg_stars", value=0.0, format="%.6f")

    c8, c9 = st.columns(2)
    review_count = c8.number_input("review_count", value=0, step=1)
    avg_review_score = c9.number_input("avg_review_score", value=0.0, format="%.6f")

    add_btn = st.button("✅ Ajouter", type="primary")

    if add_btn:
        payload = {
            "agency_id": str(uuid.uuid4()),
            "name": name,
            "city": city,
            "address": address,
            "latitude": float(latitude),
            "longitude": float(longitude),
            "final_score": float(final_score),
            "avg_stars": float(avg_stars),
            "review_count": int(review_count),
            "avg_review_score": float(avg_review_score),
        }

        r = requests.post(f"{API}/agencies", json=payload, timeout=30)
        if r.ok:
            st.success("Ajout OK ✅")
            refresh()
        else:
            st.error(r.text)

st.divider()

# ---------------- Search ----------------
search = st.text_input("Recherche (nom / ville / adresse)", "")

# ---------------- Table ----------------
try:
    df = load_table()
except Exception as e:
    st.error(f"API indisponible. Lance d'abord Flask. Détail: {e}")
    st.stop()

if df.empty:
    st.info("Aucune agence trouvée.")
    st.stop()

df_view = df.copy()
if search.strip():
    s = search.strip().lower()
    mask = (
        df_view.get("name", "").astype(str).str.lower().str.contains(s, na=False)
        | df_view.get("city", "").astype(str).str.lower().str.contains(s, na=False)
        | df_view.get("address", "").astype(str).str.lower().str.contains(s, na=False)
    )
    df_view = df_view[mask].copy()

st.caption(f"Agences affichées : {len(df_view)}")

edited = st.data_editor(
    df_view,
    use_container_width=True,
    height=720,
    num_rows="fixed",
    column_config={
        "Supprimer": st.column_config.CheckboxColumn("🗑 Supprimer"),
        "agency_id": st.column_config.TextColumn("agency_id", width="medium"),
        "name": st.column_config.TextColumn("Nom", width="large"),
        "city": st.column_config.TextColumn("Ville", width="medium"),
        "address": st.column_config.TextColumn("Adresse", width="large"),
        "final_score": st.column_config.NumberColumn("final_score", format="%.4f", width="small"),
        "avg_stars": st.column_config.NumberColumn("avg_stars", format="%.2f", width="small"),
        "review_count": st.column_config.NumberColumn("review_count", width="small"),
        "avg_review_score": st.column_config.NumberColumn("avg_review_score", format="%.4f", width="small"),
        "latitude": st.column_config.NumberColumn("latitude", format="%.6f", width="small"),
        "longitude": st.column_config.NumberColumn("longitude", format="%.6f", width="small"),
    },
)

# ---------------- Apply changes ----------------
st.divider()
apply_btn = st.button("💾 Appliquer modifications / suppressions", type="primary")
st.caption("✅ Modifie dans le tableau ثم اضغط Apply. Pour supprimer: coche 🗑 Supprimer.")

if apply_btn:
    edited_df = pd.DataFrame(edited)

    # dict original (unique by agency_id)
    orig = {str(r["agency_id"]).strip(): r for _, r in df.iterrows()}

    # 1) Deletes
    to_delete = edited_df[edited_df["Supprimer"] == True]["agency_id"].astype(str).tolist()

    # 2) Updates
    updates = []
    for _, row in edited_df.iterrows():
        aid = str(row.get("agency_id", "")).strip()
        if not aid or aid not in orig:
            continue
        if row.get("Supprimer") is True:
            continue

        payload = {
            "name": row.get("name", ""),
            "city": row.get("city", ""),
            "address": row.get("address", ""),
            "latitude": float(row.get("latitude", 0.0) or 0.0),
            "longitude": float(row.get("longitude", 0.0) or 0.0),
            "final_score": float(row.get("final_score", 0.0) or 0.0),
            "avg_stars": float(row.get("avg_stars", 0.0) or 0.0),
            "review_count": int(row.get("review_count", 0) or 0),
            "avg_review_score": float(row.get("avg_review_score", 0.0) or 0.0),
        }

        old = orig[aid]
        changed = any(str(old.get(k, "")) != str(v) for k, v in payload.items())
        if changed:
            updates.append((aid, payload))

    errors = 0

    for aid in to_delete:
        r = requests.delete(f"{API}/agencies/{aid}", timeout=30)
        if not r.ok:
            errors += 1

    for aid, payload in updates:
        r = requests.put(f"{API}/agencies/{aid}", json=payload, timeout=30)
        if not r.ok:
            errors += 1

    if errors == 0:
        st.success(f"✅ Terminé : supprimées={len(to_delete)} | modifiées={len(updates)}")
    else:
        st.warning(f"⚠️ Terminé avec erreurs={errors} : supprimées={len(to_delete)} | modifiées={len(updates)}")

    refresh()
