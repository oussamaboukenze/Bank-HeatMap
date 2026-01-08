import os
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.title("Dashboard — Statistiques")

# ---------- Load data (CSV priority) ----------
# Mets ton fichier dans: data/final.csv  (ou data/final(1).csv)
csv_candidates = [
    os.path.join("data", "final.csv"),
    os.path.join("data", "final(1).csv"),
]

csv_path = next((p for p in csv_candidates if os.path.exists(p)), None)

if not csv_path:
    st.stop()

df = pd.read_csv(csv_path)

# Clean
df["City"] = df["City"].astype(str).str.strip().str.lower()
df["final_score"] = pd.to_numeric(df["final_score"], errors="coerce")
df["avg_stars"] = pd.to_numeric(df["avg_stars"], errors="coerce")
df["review_count"] = pd.to_numeric(df["review_count"], errors="coerce").fillna(0)

df = df.dropna(subset=["final_score"])

# ---------- KPIs ----------
total_agencies = int(len(df))
avg_final = float(df["final_score"].mean()) if total_agencies else 0.0
avg_stars = float(df["avg_stars"].mean()) if total_agencies else 0.0
total_reviews = int(df["review_count"].sum()) if total_agencies else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total agences", total_agencies)
c2.metric("Score moyen", f"{avg_final:.3f}")
c3.metric("Stars moyen", f"{avg_stars:.2f}")
c4.metric("Total reviews", total_reviews)

st.divider()

# ---------- Score buckets (3 classes) using quantiles ----------
q1 = float(df["final_score"].quantile(0.33))
q2 = float(df["final_score"].quantile(0.66))

def bucket(s):
    if s < q1:
        return "Faible"
    elif s < q2:
        return "Moyen"
    return "Élevé"

df["bucket"] = df["final_score"].apply(bucket)

counts = df["bucket"].value_counts().reindex(["Faible", "Moyen", "Élevé"]).fillna(0).astype(int)
labels = ["Faible", "Moyen", "Élevé"]
values = [int(counts["Faible"]), int(counts["Moyen"]), int(counts["Élevé"])]

# ---------- Row 1: Donut + Histogram ----------
left1, right1 = st.columns(2, gap="large")

with left1:
    st.subheader("Répartition des agences par score")
    fig, ax = plt.subplots(figsize=(4.2, 4.2))
    ax.pie(
        values,
        labels=labels,
        autopct=lambda p: f"{p:.1f}%" if sum(values) else "",
        startangle=90,
        colors=["red", "orange", "green"],
        textprops={"fontsize": 10},
    )
    centre_circle = plt.Circle((0, 0), 0.60, fc="white")
    ax.add_artist(centre_circle)
    ax.axis("equal")
    st.pyplot(fig, clear_figure=True)
    
with right1:
    st.subheader("Distribution des scores")
    bins = 12
    hist = df["final_score"].dropna()

    # CORRECTION ICI
    cats = pd.cut(hist, bins=bins, include_lowest=True)
    counts_hist = cats.value_counts().sort_index()

    hist_df = pd.DataFrame(
        {"interval": counts_hist.index.astype(str), "count": counts_hist.values}
    ).set_index("interval")

    st.bar_chart(hist_df["count"])


# ---------- Row 2: Top cities + Scatter ----------
left2, right2 = st.columns(2, gap="large")

with left2:
    st.subheader("Top 10 villes par score moyen")
    top_cities = (
        df.groupby("City", as_index=False)
        .agg(avg_final=("final_score", "mean"), agencies=("BusinessName", "count"))
        .sort_values("avg_final", ascending=False)
        .head(10)
    )
    if not top_cities.empty:
        chart_df = top_cities.set_index("City")[["avg_final"]]
        st.bar_chart(chart_df["avg_final"])

with right2:
    st.subheader("Relation score vs nombre d'avis")
    scatter_df = df[["review_count", "final_score"]].copy()
    # Pour éviter un axe “écrasé” si review_count a de très grandes valeurs
    scatter_df["review_count"] = scatter_df["review_count"].clip(lower=0)
    st.scatter_chart(scatter_df, x="review_count", y="final_score")
