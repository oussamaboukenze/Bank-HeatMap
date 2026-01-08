import os
import requests
import streamlit as st
import folium
from folium import Element
from streamlit_folium import st_folium
from dotenv import load_dotenv

load_dotenv()

API = f"http://{os.getenv('FLASK_HOST','127.0.0.1')}:{os.getenv('FLASK_PORT','5000')}"

st.title("Heatmap — Carte des agences")

@st.cache_data(ttl=60)
def get_cities():
    try:
        return requests.get(f"{API}/cities", timeout=30).json()
    except Exception:
        return []

def score_to_color(score) -> str:
    if score is None:
        return "#FFA500"
    s = float(score)
    if s < 0.33:
        return "#FF0000"
    elif s < 0.66:
        return "#FFA500"
    return "#00AA00"

cities = ["all"] + get_cities()

with st.sidebar:
    st.header("Filtres")
    city = st.selectbox("Ville", cities, index=0)
    min_score = st.slider("Score min", 0.0, 1.0, 0.0, 0.01)
    max_score = st.slider("Score max", 0.0, 1.0, 1.0, 0.01)

if min_score > max_score:
    min_score, max_score = max_score, min_score
    st.sidebar.info("⚠️ Min/Max inversés automatiquement.")

params = {"city": city, "min_score": min_score, "max_score": max_score}

try:
    agencies = requests.get(f"{API}/agencies/filter", params=params, timeout=30).json()
except Exception as e:
    st.error("API indisponible. Lance d'abord Flask.")
    st.code(str(e))
    st.stop()

if isinstance(agencies, dict) and agencies.get("error"):
    st.error("Erreur backend:")
    st.code(agencies["error"])
    st.stop()

if not agencies:
    st.info("Aucun résultat avec ces filtres.")
    st.stop()

avg_lat = sum(a["latitude"] for a in agencies) / len(agencies)
avg_lon = sum(a["longitude"] for a in agencies) / len(agencies)

m = folium.Map(location=[avg_lat, avg_lon], zoom_start=6, tiles="cartodbpositron")

for a in agencies:
    color = score_to_color(a.get("final_score"))
    popup = f"""<b>{a.get('name','')}</b><br/>
Ville: {a.get('city','')}<br/>
Score: {float(a.get('final_score',0)):.3f}<br/>
Adresse: {a.get('address','')}
"""
    folium.CircleMarker(
        location=[a["latitude"], a["longitude"]],
        radius=6,
        color=color,
        fill=True,
        fill_color=color,
        fill_opacity=0.85,
        weight=2,
        popup=folium.Popup(popup, max_width=350),
    ).add_to(m)

legend_html = """
<div style="
position: fixed;
bottom: 40px; left: 40px; z-index:9999;
background: white;
padding: 10px 12px;
border: 1px solid #ddd;
border-radius: 8px;
box-shadow: 0 2px 8px rgba(0,0,0,0.15);
font-size: 13px;
">
<b>Légende (final_score)</b><br/>
<span style="display:inline-block;width:12px;height:12px;background:#00AA00;border-radius:50%;margin-right:6px;"></span>
Bon (≥ 0.66)<br/>
<span style="display:inline-block;width:12px;height:12px;background:#FFA500;border-radius:50%;margin-right:6px;"></span>
Moyen (0.33 – 0.66)<br/>
<span style="display:inline-block;width:12px;height:12px;background:#FF0000;border-radius:50%;margin-right:6px;"></span>
Mauvais (&lt; 0.33)
</div>
"""
m.get_root().html.add_child(Element(legend_html))

st.caption(f"Agences affichées : {len(agencies)}")
st_folium(m, width=1200, height=650)
