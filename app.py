import streamlit as st
import pandas as pd
import plotly.express as px

# ==============================
# Configuración de la página
# ==============================
st.set_page_config(
    page_title="Dashboard M5 World Championship",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🏆 Dashboard de Análisis - M5 World Championship")

#=================================
# ESTILOS PERSONALIZADOS
#=================================

st.markdown(
    """
    <style>
    /* ================================
       SIDEBAR
    ================================ */
    [data-testid="stSidebar"] {
        background-color: #444444;
    }

    /* ================================
       MAIN
    ================================ */
    [data-testid="stAppViewContainer"] {
        background-color: #447794;
    }

    /* ================================
       TOOLBAR
    ================================ */
    div[data-testid="stToolbar"] {
        background-color: #447794;
    }

    /* ================================
       COLOR DE TODO EL OTRO TEXTO
    ================================ */
    .stApp, .stApp * {
        color: white !important;
    }

    /* ================================
       COLOR DE LAS METRICAS
    ================================ */
    [data-testid="stMetricValue"] {
        color: white !important;
    }

    /* ================================
       COLOR DE LAS ETIQUETAS DE LAS METRICAS
    ================================ */
    [data-testid="stMetricLabel"] {
      color: white !important;

    }

    /* ================================
       COLOR DE LOS ENCABEZADOS
    ================================ */
    h1, h2, h3, h4, h5, h6 {
      color: white !important;
    }

    }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <style>
    /* ================================
       COLOR DE TEXTO DEL SIDEBAR
    ================================ */
    [data-testid="stSidebar"] * {
        color: #768020 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ==============================
# Carga y limpieza de datos
# ==============================
@st.cache_data
def load_data():
    df = pd.read_csv("M5_World_Championship.csv", encoding='utf-8')

    # Función robusta para limpiar porcentajes
    def clean_percent(col):
        return (
            df[col]
            .astype(str)
            .str.replace('%', '', regex=False)
            .str.replace('-', '0', regex=False)   # reemplaza '-' por 0
            .str.strip()
            .replace({'': '0', 'nan': '0'})
            .astype(float)
        )

    # Aplicar limpieza a las columnas de porcentaje
    percent_cols = ['T_WinRate', 'T_PickPercentage', 'T_BansPercentage', 'T_PicksBansPercentage']
    for col in percent_cols:
        df[col] = clean_percent(col)

    return df

# Intentar cargar datos
try:
    df = load_data()
    st.success(f"✅ Datos cargados: {len(df)} héroes")
except Exception as e:
    st.error(f"Error al cargar los datos: {e}")
    st.stop()

# ==============================
# Métricas principales
# ==============================
st.header("📊 Métricas Principales")
met_col1, met_col2, met_col3, met_col4 = st.columns(4)

with met_col1:
    st.metric("Total de Picks", f"{df['T_Picked'].sum():,}")

with met_col2:
    st.metric("Total de Victorias", f"{df['T_Wins'].sum():,}")

with met_col3:
    avg_winrate = df['T_WinRate'].mean() / 100
    st.metric("Win Rate Promedio", f"{avg_winrate:.2%}")

with met_col4:
    st.metric("Total de Bans", f"{df['T_Banned'].sum():,}")

st.markdown("---")

# ==============================
# Sidebar - Filtros
# ==============================
st.sidebar.title("⚙️ Filtros del Dashboard")

# Filtros Tab1
st.sidebar.header("🎮 Más Pickeados")
role_g1 = st.sidebar.selectbox("Rol (Top Picks)", ["Todos"] + list(df['Roles'].unique()))
min_pick_pct = st.sidebar.slider("Pick % mínimo", 0, 52, 0)

# Filtros Tab2
st.sidebar.header("📈 Win Rate Promedio")
role_g2 = st.sidebar.selectbox("Rol (Win Rate)", ["Todos"] + list(df['Roles'].unique()))
min_picks_g2 = st.sidebar.slider("Mínimo de partidas jugadas", 0, int(df['T_Picked'].max()), 0)

# Filtros Tab3
st.sidebar.header("🚫 Más Baneados")
role_g3 = st.sidebar.selectbox("Rol (Top Bans)", ["Todos"] + list(df['Roles'].unique()))
min_ban_pct = st.sidebar.slider("Ban % mínimo", 0, 100, 0)

# ==============================
# Tabs con visualizaciones
# ==============================
tab1, tab2, tab3 = st.tabs(["Más Pickeados", "Wr Promedio", "Más Baneados"])

# --- Tab 1: Más Pickeados ---
with tab1:
    st.subheader("🎮 Héroes Pickeados (Gráfico de Dispersión)")

    if role_g1 == "Todos":
        filtered_g1 = df[df['T_PickPercentage'] >= min_pick_pct]
    else:
        filtered_g1 = df[(df['Roles'] == role_g1) & (df['T_PickPercentage'] >= min_pick_pct)]

    fig1 = px.scatter(
        filtered_g1,
        x="T_Picked",
        y="T_WinRate",
        color="Roles",
        hover_name="Hero",
        title="Dispersión de Héroes según Picks y Win Rate"
    )
    st.plotly_chart(fig1, use_container_width=True)

# --- Tab 2: Win Rate Promedio ---
with tab2:
    st.subheader("📈 Win Rate Promedio por Rol")

    if role_g2 == "Todos":
        filtered_g2 = df[df['T_Picked'] >= min_picks_g2]
    else:
        filtered_g2 = df[(df['Roles'] == role_g2) & (df['T_Picked'] >= min_picks_g2)]

    winrate_roles = filtered_g2.groupby('Roles')['T_WinRate'].mean().reset_index()

    fig2 = px.bar(
        winrate_roles,
        x='Roles',
        y='T_WinRate',
        color='Roles',
        text='T_WinRate',
        title="Win Rate Promedio por Rol"
    )
    st.plotly_chart(fig2, use_container_width=True)

# --- Tab 3: Más Baneados ---
with tab3:
    st.subheader("🚫 Héroes Baneados (Gráfico de Burbujas)")

    if role_g3 == "Todos":
        filtered_g3 = df[df['T_BansPercentage'] >= min_ban_pct]
    else:
        filtered_g3 = df[(df['Roles'] == role_g3) & (df['T_BansPercentage'] >= min_ban_pct)]

    if filtered_g3.empty:
        st.warning("⚠️ No hay héroes que cumplan con los filtros seleccionados.")
    else:
        fig3 = px.scatter(
            filtered_g3,
            x='T_Banned',
            y='T_WinRate',
            size='T_BansPercentage',
            color='Roles',
            hover_name='Hero',
            size_max=40,
            title="Burbujas: Bans vs Win Rate por Héroe"
        )
        st.plotly_chart(fig3, use_container_width=True)