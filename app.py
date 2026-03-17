import streamlit as st
import pandas as pd

# =============================================================================
# PASO 1: Configurar la pagina y cargar los datos
# =============================================================================

st.set_page_config(page_title="SuperTienda CR", layout="wide")

df = pd.read_csv("supertienda_cr.csv")

df["Fecha_Orden"] = pd.to_datetime(df["Fecha_Orden"])
df["Año"] = df["Fecha_Orden"].dt.year

# =============================================================================
# PASO 6: Filtros en el sidebar
# =============================================================================

def obtener_opciones(df: pd.DataFrame) -> dict:
    return {
        "años": sorted(df["Año"].unique().tolist()),
        "categorias": sorted(df["Categoria"].unique().tolist()),
        "regiones": sorted(df["Region"].unique().tolist()),
    }

opciones = obtener_opciones(df)

años_sel = st.sidebar.multiselect("Año", opciones["años"])
cats_sel = st.sidebar.multiselect("Categoria", opciones["categorias"])
regs_sel = st.sidebar.multiselect("Region", opciones["regiones"])

def filtrar_datos(df, años=None, categorias=None, regiones=None):
    resultado = df.copy()
    if años:
        resultado = resultado[resultado["Año"].isin(años)]
    if categorias:
        resultado = resultado[resultado["Categoria"].isin(categorias)]
    if regiones:
        resultado = resultado[resultado["Region"].isin(regiones)]
    return resultado

df_filtrado = filtrar_datos(
df,
años=años_sel or None,
categorias=cats_sel or None,
regiones=regs_sel or None,
)

# =============================================================================
# PASO 2: Titulo y resumen general (KPIs)
# =============================================================================

st.title("SuperTienda CR")

def calcular_resumen(df: pd.DataFrame) -> dict:return {
        "ventas": round(df["Ventas"].sum(), 2),
        "ganancia": round(df["Ganancia"].sum(), 2),
        "ordenes": df["ID_Orden"].nunique(),
    }

calcular_resumen(df_filtrado)

resumen = calcular_resumen(df_filtrado)

col1, col2, col3 = st.columns(3)
col1.metric("Ventas Totales", f"${resumen['ventas']:,.0f}")
col2.metric("Ganancia Total", f"${resumen['ganancia']:,.0f}")
col3.metric("Ordenes", resumen['ordenes'])

# =============================================================================
# PASO 3: Grafico de ventas por mes
# =============================================================================

def ventas_por_mes(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Año_Mes"] = pd.to_datetime(df["Fecha_Orden"]).dt.to_period("M").astype(str)
    return (
        df.groupby("Año_Mes")["Ventas"].sum()
        .reset_index().sort_values("Año_Mes")
        .round(2)
    )

ventas_por_mes(df_filtrado)
st.subheader("Ventas por Mes")
st.line_chart(ventas_por_mes(df_filtrado), x="Año_Mes", y="Ventas")

# =============================================================================
# PASO 4: Graficos de barras por categoria y por region
# =============================================================================

izq, der = st.columns(2)

def ventas_por_categoria(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("Categoria")["Ventas"].sum()
        .reset_index().sort_values("Ventas", ascending=False)
        .round(2)
    )

ventas_por_categoria(df_filtrado)

with izq:
    st.subheader("Ventas por Categoria")
    st.bar_chart(ventas_por_categoria(df_filtrado), x="Categoria", y="Ventas")

def ventas_por_region(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("Region")["Ventas"].sum()
        .reset_index().sort_values("Ventas", ascending=False)
        .round(2)
    )

ventas_por_region(df_filtrado)

with der:
    st.subheader("Ventas por Región")
    st.bar_chart(ventas_por_region(df_filtrado), x="Region", y="Ventas")

# =============================================================================
# PASO 5: Tabla de datos
# =============================================================================

st.subheader("Tabla de datos")

st.dataframe(df, use_container_width=True, hide_index=True)
