import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import datetime
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)

# ===============================
# CONFIGURATION PAGE
# ===============================
st.set_page_config(
    page_title="Dashboard Base FATIMA",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===============================
# STYLE
# ===============================
st.markdown("""
<style>
.main-header {
    font-size: 2.4rem;
    font-weight: bold;
    text-align: center;
    color: #1f77b4;
}
</style>
""", unsafe_allow_html=True)

# ===============================
# CHARGEMENT DES DONNÉES
# ===============================
@st.cache_data
def load_data():
    file_path = "Base_FATIMA.xlsx"
    if not os.path.exists(file_path):
        st.error("❌ Base_FATIMA.xlsx introuvable")
        st.stop()
    df = pd.read_excel(file_path)
    return df

# ===============================
# KPI GÉOLOGIQUES SIMPLES
# ===============================
def create_kpis(df):
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("📊 Échantillons", len(df))

    with col2:
        if "LITHOLOGIE" in df.columns:
            st.metric("🧱 Lithologies", df["LITHOLOGIE"].nunique())

    with col3:
        if "ZONE" in df.columns:
            st.metric("📍 Zones", df["ZONE"].nunique())

    with col4:
        if "TENEUR" in df.columns:
            st.metric("⛏️ Teneur moyenne", f"{df['TENEUR'].mean():.2f}")

# ===============================
# ANALYSES
# ===============================
def analysis_lithology(df):
    st.subheader("🧱 Répartition par lithologie")
    fig = px.histogram(df, x="LITHOLOGIE")
    st.plotly_chart(fig, use_container_width=True)

def analysis_zone(df):
    st.subheader("📍 Répartition par zone")
    fig = px.bar(df.groupby("ZONE", as_index=False).size(),
                 x="ZONE", y="size")
    st.plotly_chart(fig, use_container_width=True)

def analysis_teneur(df):
    st.subheader("⛏️ Distribution des teneurs")
    fig = px.histogram(df, x="TENEUR", nbins=30)
    st.plotly_chart(fig, use_container_width=True)

# ===============================
# MAIN
# ===============================
def main():
    st.markdown('<div class="main-header">📊 Dashboard Base FATIMA</div>',
                unsafe_allow_html=True)

    df = load_data()

    st.success("✅ Base FATIMA chargée avec succès")

    st.subheader("🔎 Colonnes disponibles")
    st.write(df.columns.tolist())

    # ===== SIDEBAR =====
    st.sidebar.header("🎛️ Filtres")

    if "LITHOLOGIE" in df.columns:
        litho = st.sidebar.multiselect(
            "Lithologie",
            df["LITHOLOGIE"].dropna().unique(),
            default=df["LITHOLOGIE"].dropna().unique()
        )
        df = df[df["LITHOLOGIE"].isin(litho)]

    if "ZONE" in df.columns:
        zone = st.sidebar.multiselect(
            "Zone",
            df["ZONE"].dropna().unique(),
            default=df["ZONE"].dropna().unique()
        )
        df = df[df["ZONE"].isin(zone)]

    if df.empty:
        st.warning("⚠️ Aucune donnée après filtrage")
        st.stop()

    # ===== KPI =====
    create_kpis(df)

    st.markdown("---")

    # ===== TABS =====
    tabs = st.tabs(["🧱 Lithologie", "📍 Zones", "⛏️ Teneurs", "📄 Données"])

    with tabs[0]:
        if "LITHOLOGIE" in df.columns:
            analysis_lithology(df)

    with tabs[1]:
        if "ZONE" in df.columns:
            analysis_zone(df)

    with tabs[2]:
        if "TENEUR" in df.columns:
            analysis_teneur(df)

    with tabs[3]:
        st.dataframe(df)

    # ===== FOOTER =====
    st.markdown("---")
    st.markdown(
        f"<div style='text-align:center;color:#666'>"
        f"Dernière mise à jour : {datetime.now().strftime('%d/%m/%Y %H:%M')} | "
        f"{len(df)} lignes analysées"
        f"</div>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
