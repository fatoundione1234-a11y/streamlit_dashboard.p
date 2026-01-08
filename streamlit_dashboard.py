import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Configuration de la page
st.set_page_config(
    page_title="Dashboard BASE FATIMA",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé pour le style
st.markdown("""
    <style>
    .main {
        background-color: #f5f7fa;
    }
    .stMetric {
        background-color: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    h1 {
        color: #1f4788;
        font-family: 'Arial', sans-serif;
        font-weight: 700;
    }
    h2, h3 {
        color: #2c5aa0;
        font-family: 'Arial', sans-serif;
    }
    .reportview-container .markdown-text-container {
        font-family: 'Arial', sans-serif;
    }
    div[data-testid="stSidebarNav"] {
        background-color: #1f4788;
    }
    .css-1d391kg {
        padding: 2rem 1rem;
    }
    </style>
    """, unsafe_allow_html=True)

# Fonction pour charger les données
@st.cache_data
def load_data():
    try:
        df = pd.read_excel('BASE FATIMA.xlsx')
        # Nettoyer les noms de colonnes
        df.columns = [f'Colonne_{i+1}' if 'Unnamed' in str(col) else col for i, col in enumerate(df.columns)]
        return df
    except Exception as e:
        st.error(f"Erreur lors du chargement du fichier : {e}")
        return None

# Sidebar
with st.sidebar:
    st.image("https://via.placeholder.com/150x150.png?text=LOGO", width=150)
    st.title("📊 Navigation")
    st.markdown("---")
    
    page = st.radio(
        "Choisir une section",
        ["🏠 Accueil", "📈 Analyse des données", "📊 Visualisations", "📋 Données brutes", "ℹ️ À propos"]
    )
    
    st.markdown("---")
    st.markdown(f"**Date**: {datetime.now().strftime('%d/%m/%Y')}")
    st.markdown(f"**Heure**: {datetime.now().strftime('%H:%M')}")

# Charger les données
df = load_data()

if df is not None:
    # PAGE ACCUEIL
    if page == "🏠 Accueil":
        st.title("🏠 Dashboard BASE FATIMA")
        st.markdown("### Bienvenue sur votre tableau de bord analytique")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="📊 Total Lignes",
                value=len(df),
                delta="Données complètes"
            )
        
        with col2:
            st.metric(
                label="📋 Colonnes",
                value=len(df.columns),
                delta="Variables"
            )
        
        with col3:
            valeurs_manquantes = df.isnull().sum().sum()
            st.metric(
                label="⚠️ Valeurs manquantes",
                value=valeurs_manquantes,
                delta=f"{(valeurs_manquantes/df.size)*100:.1f}%"
            )
        
        with col4:
            st.metric(
                label="💾 Taille mémoire",
                value=f"{df.memory_usage(deep=True).sum()/1024:.1f} KB",
                delta="Optimisé"
            )
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📌 Aperçu des données")
            st.dataframe(df.head(10), use_container_width=True)
        
        with col2:
            st.markdown("### 📊 Statistiques descriptives")
            st.dataframe(df.describe(), use_container_width=True)
    
    # PAGE ANALYSE
    elif page == "📈 Analyse des données":
        st.title("📈 Analyse Approfondie des Données")
        
        tab1, tab2, tab3 = st.tabs(["🔍 Vue d'ensemble", "📊 Distribution", "🔗 Corrélations"])
        
        with tab1:
            st.markdown("### 🔍 Informations générales")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Types de données")
                type_info = pd.DataFrame({
                    'Colonne': df.columns,
                    'Type': df.dtypes.values,
                    'Non-Null': df.count().values
                })
                st.dataframe(type_info, use_container_width=True)
            
            with col2:
                st.markdown("#### Valeurs manquantes par colonne")
                missing_data = pd.DataFrame({
                    'Colonne': df.columns,
                    'Manquantes': df.isnull().sum().values,
                    'Pourcentage': (df.isnull().sum().values / len(df) * 100).round(2)
                })
                st.dataframe(missing_data, use_container_width=True)
                
                # Graphique des valeurs manquantes
                fig = px.bar(
                    missing_data,
                    x='Colonne',
                    y='Pourcentage',
                    title='Pourcentage de valeurs manquantes',
                    color='Pourcentage',
                    color_continuous_scale='Reds'
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            st.markdown("### 📊 Distribution des données")
            
            # Sélection de colonne
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            
            if numeric_cols:
                selected_col = st.selectbox("Choisir une colonne numérique", numeric_cols)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Histogramme
                    fig_hist = px.histogram(
                        df,
                        x=selected_col,
                        title=f'Distribution de {selected_col}',
                        color_discrete_sequence=['#1f4788']
                    )
                    st.plotly_chart(fig_hist, use_container_width=True)
                
                with col2:
                    # Box plot
                    fig_box = px.box(
                        df,
                        y=selected_col,
                        title=f'Box Plot de {selected_col}',
                        color_discrete_sequence=['#2c5aa0']
                    )
                    st.plotly_chart(fig_box, use_container_width=True)
            else:
                st.info("Aucune colonne numérique détectée dans le dataset.")
        
        with tab3:
            st.markdown("### 🔗 Matrice de corrélation")
            
            numeric_df = df.select_dtypes(include=['number'])
            
            if len(numeric_df.columns) > 1:
                corr_matrix = numeric_df.corr()
                
                fig_corr = px.imshow(
                    corr_matrix,
                    title='Matrice de corrélation',
                    color_continuous_scale='RdBu',
                    aspect='auto',
                    text_auto='.2f'
                )
                st.plotly_chart(fig_corr, use_container_width=True)
            else:
                st.info("Pas assez de colonnes numériques pour calculer les corrélations.")
    
    # PAGE VISUALISATIONS
    elif page == "📊 Visualisations":
        st.title("📊 Visualisations Interactives")
        
        viz_type = st.selectbox(
            "Type de visualisation",
            ["Graphique en barres", "Graphique linéaire", "Scatter plot", "Pie chart"]
        )
        
        col1, col2 = st.columns(2)
        
        all_cols = df.columns.tolist()
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        
        with col1:
            x_col = st.selectbox("Axe X", all_cols)
        
        with col2:
            y_col = st.selectbox("Axe Y", numeric_cols if numeric_cols else all_cols)
        
        if viz_type == "Graphique en barres":
            fig = px.bar(df, x=x_col, y=y_col, color_discrete_sequence=['#1f4788'])
        elif viz_type == "Graphique linéaire":
            fig = px.line(df, x=x_col, y=y_col, color_discrete_sequence=['#2c5aa0'])
        elif viz_type == "Scatter plot":
            fig = px.scatter(df, x=x_col, y=y_col, color_discrete_sequence=['#3d6ab3'])
        else:  # Pie chart
            fig = px.pie(df, names=x_col, values=y_col)
        
        st.plotly_chart(fig, use_container_width=True)
    
    # PAGE DONNÉES BRUTES
    elif page == "📋 Données brutes":
        st.title("📋 Données Brutes")
        
        st.markdown("### Filtrer les données")
        
        col1, col2 = st.columns(2)
        
        with col1:
            filter_col = st.selectbox("Colonne à filtrer", ["Aucun"] + df.columns.tolist())
        
        if filter_col != "Aucun":
            with col2:
                unique_vals = df[filter_col].unique()
                filter_val = st.multiselect("Valeurs", unique_vals)
            
            if filter_val:
                filtered_df = df[df[filter_col].isin(filter_val)]
            else:
                filtered_df = df
        else:
            filtered_df = df
        
        st.markdown(f"**Affichage de {len(filtered_df)} lignes sur {len(df)}**")
        st.dataframe(filtered_df, use_container_width=True)
        
        # Téléchargement
        csv = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Télécharger les données (CSV)",
            data=csv,
            file_name=f'data_filtered_{datetime.now().strftime("%Y%m%d_%H%M")}.csv',
            mime='text/csv'
        )
    
    # PAGE À PROPOS
    else:
        st.title("ℹ️ À propos")
        
        st.markdown("""
        ### 📊 Dashboard BASE FATIMA
        
        Ce dashboard a été conçu pour analyser et visualiser les données du fichier BASE FATIMA.xlsx
        
        **Fonctionnalités principales:**
        - 🏠 Vue d'ensemble avec métriques clés
        - 📈 Analyses statistiques approfondies
        - 📊 Visualisations interactives personnalisables
        - 📋 Exploration des données brutes avec filtres
        - 💾 Export des données en CSV
        
        **Technologies utilisées:**
        - Streamlit pour l'interface
        - Plotly pour les visualisations
        - Pandas pour le traitement des données
        
        ---
        
        *Développé avec ❤️ pour l'analyse de données*
        """)

else:
    st.error("Impossible de charger le fichier. Assurez-vous que 'BASE FATIMA.xlsx' est dans le même dossier que ce script.")