import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import date

st.set_page_config(
    page_title="NORMAMB | Marco Normativo Ambiental",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="expanded"
)

ROOT = Path(__file__).parent
DATA = ROOT / "data"
CSV_PATH = DATA / "normas.csv"

# ---------- Diseño ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');
:root { --navy:#071827; --panel:#102b43; --blue:#1687d9; --cyan:#22d3ee; --muted:#9fb4c8; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background: radial-gradient(circle at 75% 0%, #123b5b 0, #0a2034 42%, #071827 100%); color:#eef6ff; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#081b2c,#0d2b43); border-right:1px solid #24445d; }
[data-testid="stSidebar"] * { color:#e8f3ff; }
.block-container { padding-top:1.5rem; padding-bottom:3rem; max-width:1450px; }
.hero { background:linear-gradient(115deg,#0754c7,#087fd1 58%,#0aa5c2); border:1px solid #2c9ce8; border-radius:22px; padding:34px 38px; box-shadow:0 18px 55px #00172d80; margin-bottom:22px; }
.hero h1 { font-family:'Manrope',sans-serif; font-size:clamp(2rem,4vw,3.1rem); font-weight:800; color:white; margin:0; letter-spacing:-1.2px; }
.hero p { color:#e2f2ff; font-size:1.05rem; margin:10px 0 0; }
.hero small { color:#d0e8ff; }
.section-title { color:#26c6f4; font-family:'Manrope',sans-serif; font-weight:800; font-size:1.65rem; margin:1.2rem 0 .3rem; }
.subtle { color:#a9bfd2; }
.panel { background:linear-gradient(145deg,#123653,#10283f); border:1px solid #28506d; border-radius:16px; padding:22px; box-shadow:0 10px 28px #00132355; }
.metric-card { background:linear-gradient(145deg,#123b56,#10283d); border:1px solid #2b5977; border-radius:15px; padding:18px; min-height:120px; }
.metric-label { color:#aac3d8; font-size:.88rem; }
.metric-value { font-family:'Manrope'; font-size:2rem; font-weight:800; color:#fff; }
.metric-note { color:#8ddcf3; font-size:.82rem; }
.info-strip { background:#0c352d; border:1px solid #17634e; border-radius:12px; padding:15px 18px; color:#d8fff0; }
.warning-strip { background:#3b2d12; border:1px solid #86611b; border-radius:12px; padding:14px 17px; color:#ffedbd; }
div[data-testid="stMetric"] { background:#123653; border:1px solid #28506d; padding:15px; border-radius:14px; }
div[data-testid="stMetric"] label { color:#aac3d8 !important; }
.stButton>button { border-radius:10px; border:1px solid #2777b8; background:#103e69; color:#f4faff; font-weight:700; }
.stButton>button:hover { background:#1767a6; border-color:#36b4ed; color:white; }
a { color:#67d7ff !important; }
[data-testid="stDataFrame"] { border:1px solid #28506d; border-radius:12px; }
hr { border-color:#294a62; }
</style>
""", unsafe_allow_html=True)

# ---------- Datos de referencia iniciales ----------
# Los valores comparativos son los que se muestran como referencia en las capturas
# y deben verificarse contra la versión vigente de cada norma antes de uso oficial.
def load_data():
    if CSV_PATH.exists():
        try:
            return pd.read_csv(CSV_PATH).fillna("")
        except Exception:
            pass
    return pd.DataFrame(columns=["categoria","nombre","norma","anio","contaminante","valor","unidad","periodo","entidad","enlace","descripcion","estado"])

def metric_card(label, value, note=""):
    st.markdown(f"""<div class="metric-card"><div class="metric-label">{label}</div>
    <div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>""", unsafe_allow_html=True)

def title(text, sub=None):
    st.markdown(f'<div class="section-title">{text}</div>', unsafe_allow_html=True)
    if sub: st.markdown(f'<div class="subtle">{sub}</div>', unsafe_allow_html=True)

df = load_data()

with st.sidebar:
    st.markdown("## 🌎 NORMAMB")
    st.caption("Plataforma de consulta ambiental")
    st.markdown("---")
    st.markdown("### 🔎 Búsqueda rápida")
    quick = st.text_input("Buscar normativa", placeholder="Ej.: PM2.5, ECA, protocolo...")
    st.markdown("---")
    menu = st.radio(
        "SECCIONES",
        ["🏠 Inicio","📑 Estándares ECA","🏭 Límites LMP","📘 Protocolos",
         "📐 Lineamientos","⚖️ Control de emisiones","🌐 Internacional",
         "📊 Estadísticas","🔎 Buscador normativo","ℹ️ Información"],
        label_visibility="visible"
    )
    st.markdown("---")
    st.markdown("### 📌 Información")
    st.caption("Repositorio de consulta y apoyo académico.")
    st.caption(f"Actualización de interfaz: {date.today().strftime('%d/%m/%Y')}")
    st.caption("Verifica siempre la publicación oficial y sus modificatorias.")

# ---------- Encabezado ----------
st.markdown("""
<div class="hero">
  <h1>🌎 NORMAMB</h1>
  <p>Sistema Integral de Consulta del Marco Normativo Ambiental</p>
  <hr style="border-color:#ffffff45">
  <small>Calidad del aire · Estándares ambientales · Límites de emisión · Protocolos · Referencias internacionales</small>
</div>
""", unsafe_allow_html=True)

if quick.strip():
    q = quick.strip().lower()
    searchable = df.astype(str).apply(lambda col: col.str.lower().str.contains(q, na=False)).any(axis=1)
    results = df[searchable]
    title("🔎 Resultados de búsqueda", f"Coincidencias para: {quick}")
    if results.empty:
        st.info("No se encontraron coincidencias en el catálogo cargado. Prueba con otro término o agrega registros al archivo data/normas.csv.")
    else:
        st.dataframe(results, use_container_width=True, hide_index=True)
    st.stop()

# ---------- Inicio ----------
if menu == "🏠 Inicio":
    title("📊 Sistema de Información sobre Calidad Ambiental en el Perú",
          "Una plataforma organizada para consultar, comparar y estudiar instrumentos normativos.")
    st.markdown("""<div class="panel">
    <h3 style="color:white;margin-top:0">Consulta normativa en un solo lugar</h3>
    <p style="color:#b9cddd">Explora Estándares de Calidad Ambiental (ECA), Límites Máximos Permisibles (LMP),
    protocolos de monitoreo, lineamientos técnicos, control de emisiones y referencias internacionales.</p>
    </div>""", unsafe_allow_html=True)
    st.write("")
    c1,c2,c3,c4 = st.columns(4)
    metric_card("Registros en catálogo", f"{len(df)}", "Elementos cargados en normas.csv")
    metric_card("Categorías", f"{df['categoria'].nunique() if not df.empty else 0}", "Clasificación documental")
    metric_card("Contaminantes", f"{df['contaminante'].nunique() if not df.empty else 0}", "Variables registradas")
    metric_card("Países de referencia", "4+", "Perú y referencias regionales")
    title("📂 Explora el marco normativo", "Accede a cada componente del sistema.")
    cards = [
        ("📑","ECA","Estándares de Calidad Ambiental","Valores de calidad del aire"),
        ("🏭","LMP","Límites Máximos Permisibles","Emisiones y fuentes"),
        ("📘","Protocolos","Procedimientos de monitoreo","Muestreo y evaluación"),
        ("📐","Lineamientos","Guías técnicas","Criterios y metodologías"),
        ("⚖️","Control de emisiones","Tecnologías y marco legal","Prevención y fiscalización"),
        ("🌐","Internacional","OMS, EPA y Latinoamérica","Comparación de referencias")
    ]
    cols = st.columns(3)
    for i,(emoji,name,desc,sub) in enumerate(cards):
        with cols[i%3]:
            st.markdown(f"""<div class="panel" style="min-height:170px;margin-bottom:12px">
            <div style="font-size:2rem">{emoji}</div><h3 style="color:#26c6f4">{name}</h3>
            <div style="color:#dceafa">{desc}</div><small style="color:#9fb4c8">{sub}</small></div>""",unsafe_allow_html=True)
    title("📈 Comparativa: estándares peruanos vs. OMS",
          "Valores mostrados como referencia educativa; comprueba periodo, unidad y norma vigente antes de citarlos.")
    comparison = pd.DataFrame([
        ["PM2.5 anual",25,5],["PM2.5 24 h",50,15],["PM10 anual",50,15],
        ["PM10 24 h",100,45],["SO₂ 24 h",250,40],["NO₂ anual",100,10]
    ],columns=["Contaminante / periodo","Perú (ECA)","OMS 2021"])
    fig = go.Figure()
    fig.add_bar(name="Perú (ECA)",x=comparison.iloc[:,0],y=comparison.iloc[:,1],marker_color="#ff8a00")
    fig.add_bar(name="OMS 2021",x=comparison.iloc[:,0],y=comparison.iloc[:,2],marker_color="#06c66b")
    fig.update_layout(barmode="group",height=430,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        font_color="#eaf4ff",yaxis_title="Concentración (µg/m³)",legend_title="")
    st.plotly_chart(fig,use_container_width=True)
    st.markdown('<div class="warning-strip">⚠️ Nota de rigor: las comparaciones son una síntesis visual basada en los valores que aparecían en la página de referencia. Antes de emplearlas en informes, valida cada valor con el decreto, guía y periodo de promedio correspondiente.</div>',unsafe_allow_html=True)
    title("🌎 Perú en el contexto latinoamericano","Comparación ilustrativa de PM2.5 anual según los datos visibles en la página original.")
    regional = pd.DataFrame({"País":["Chile","Colombia","México","Brasil","Perú","Argentina"],"PM2.5 anual (µg/m³)":[20,25,12,20,25,15]})
    fig2=px.bar(regional,x="País",y="PM2.5 anual (µg/m³)",color="País",text="PM2.5 anual (µg/m³)")
    fig2.update_layout(showlegend=False,height=350,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#eaf4ff")
    st.plotly_chart(fig2,use_container_width=True)
    st.markdown('<div class="warning-strip">Los datos regionales requieren normalizar año de adopción, periodo de promedio y tipo de estándar. No representan necesariamente la regulación vigente de cada país.</div>',unsafe_allow_html=True)
    title("🕰️ Evolución histórica del marco regulatorio")
    timeline = pd.DataFrame([
        [1996,"Primeros instrumentos ambientales generales (referencia histórica)"],
        [2001,"Ley del Sistema Nacional de Evaluación del Impacto Ambiental – Ley 27446"],
        [2003,"Reglamento de estándares nacionales de calidad ambiental del aire – D.S. 074-2001-PCM (hito previo; fecha de aplicación normativa)"],
        [2005,"Ley General del Ambiente – Ley 28611 (publicada en 2005)"],
        [2008,"Creación del Ministerio del Ambiente – D. Leg. 1013"],
        [2017,"ECA para Aire – D.S. 003-2017-MINAM"],
        [2019,"Protocolo Nacional de Monitoreo de la Calidad Ambiental del Aire – D.S. 010-2019-MINAM"]
    ],columns=["Año","Hito"])
    fig3=px.scatter(timeline,x="Año",y=[1]*len(timeline),text="Hito")
    fig3.update_traces(marker=dict(size=14,color="#22d3ee"),textposition="top center")
    fig3.update_layout(height=360,showlegend=False,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#eaf4ff",
        yaxis=dict(visible=False),xaxis_title="Año",margin=dict(t=70,b=30))
    st.plotly_chart(fig3,use_container_width=True)
    st.markdown('<div class="info-strip">✓ Beneficios del sistema: consulta organizada, visualizaciones interactivas, búsqueda por tema y acceso a referencias documentales. La validación legal debe realizarse en la fuente oficial.</div>',unsafe_allow_html=True)
    st.write("")
    a,b,c=st.columns(3)
    with a: title("🌎 Marco normativo"); st.write("Sistema de consulta de normas ambientales para la gestión y control de la calidad del aire en el Perú.")
    with b: title("🎓 Institución"); st.write("Universidad Nacional de Moquegua · Facultad de Ingeniería y Arquitectura · Escuela Profesional de Ingeniería Ambiental.")
    with c: title("👨‍🏫 Docente"); st.write("Prof. Dr. José Antonio Valeriano Zapana. Los datos de contacto deben confirmarse antes de publicarse.")
    st.markdown('<div class="panel"><h3 style="color:#26c6f4;text-align:center">👥 Equipo de desarrollo</h3><p style="text-align:center;color:#c3d6e7">Estudiantes de Ingeniería Ambiental · UNAM</p></div>',unsafe_allow_html=True)

# ---------- Secciones documentales ----------
elif menu in ["📑 Estándares ECA","🏭 Límites LMP","📘 Protocolos","📐 Lineamientos","⚖️ Control de emisiones","🌐 Internacional"]:
    category_map={"📑 Estándares ECA":"ECA","🏭 Límites LMP":"LMP","📘 Protocolos":"Protocolos","📐 Lineamientos":"Lineamientos","⚖️ Control de emisiones":"Control de emisiones","🌐 Internacional":"Internacional"}
    cat=category_map[menu]
    title(menu, "Catálogo de consulta. Los documentos deben enlazarse a sus versiones oficiales y modificatorias.")
    if df.empty:
        st.warning("Todavía no hay registros en el catálogo. Agrega filas al archivo data/normas.csv para alimentar esta sección.")
    else:
        subset=df[df["categoria"].astype(str).str.lower()==cat.lower()]
        if subset.empty:
            st.info(f"No hay registros cargados para {cat}.")
        else:
            f1,f2=st.columns(2)
            with f1: contaminant=st.selectbox("Filtrar por contaminante",["Todos"]+sorted([x for x in subset["contaminante"].astype(str).unique() if x]))
            with f2: year=st.selectbox("Filtrar por año",["Todos"]+sorted([str(x) for x in subset["anio"].unique() if str(x)],reverse=True))
            view=subset.copy()
            if contaminant!="Todos": view=view[view["contaminante"]==contaminant]
            if year!="Todos": view=view[view["anio"].astype(str)==year]
            st.dataframe(view,use_container_width=True,hide_index=True)
            for _,r in view.iterrows():
                with st.expander(f"{r.get('nombre','Normativa')} · {r.get('norma','')}"):
                    st.write(r.get("descripcion",""))
                    if r.get("enlace",""): st.link_button("Abrir fuente/documento",r["enlace"])

# ---------- Estadísticas ----------
elif menu=="📊 Estadísticas":
    title("📊 Estadísticas del catálogo","Indicadores calculados a partir de los registros incluidos en data/normas.csv.")
    if df.empty: st.info("Carga registros en normas.csv para visualizar estadísticas.")
    else:
        x,y,z=st.columns(3)
        x.metric("Documentos",len(df)); y.metric("Categorías",df.categoria.nunique()); z.metric("Años registrados",df.anio.nunique())
        counts=df.groupby("categoria").size().reset_index(name="Cantidad")
        fig=px.pie(counts,names="categoria",values="Cantidad",hole=.55)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",font_color="#eaf4ff")
        st.plotly_chart(fig,use_container_width=True)
        if "anio" in df:
            yearly=df[df.anio.astype(str).str.match(r"^\d{4}$")].groupby("anio").size().reset_index(name="Documentos")
            if not yearly.empty:
                fig2=px.bar(yearly,x="anio",y="Documentos")
                fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font_color="#eaf4ff")
                st.plotly_chart(fig2,use_container_width=True)

# ---------- Buscador ----------
elif menu=="🔎 Buscador normativo":
    title("🔎 Buscador normativo","Busca por nombre, número de norma, contaminante, entidad o descripción.")
    query=st.text_input("¿Qué normativa necesitas?",placeholder="Ej.: D.S. 003-2017-MINAM, PM10, monitoreo...")
    if query:
        if df.empty: st.info("El catálogo está vacío.")
        else:
            mask=df.astype(str).apply(lambda c:c.str.contains(query,case=False,na=False)).any(axis=1)
            res=df[mask]
            st.write(f"Resultados encontrados: {len(res)}")
            st.dataframe(res,use_container_width=True,hide_index=True)
            if not res.empty:
                st.download_button("⬇️ Descargar resultados CSV",res.to_csv(index=False).encode("utf-8-sig"),"resultados_normamb.csv","text/csv")
    if not df.empty:
        st.download_button("⬇️ Descargar catálogo completo",df.to_csv(index=False).encode("utf-8-sig"),"catalogo_normamb.csv","text/csv")

# ---------- Información ----------
elif menu=="ℹ️ Información":
    title("ℹ️ Acerca de NORMAMB")
    st.markdown("""<div class="panel">
    <h3 style="color:#26c6f4">Propósito</h3>
    <p>Facilitar la consulta académica y técnica del marco normativo relacionado con la calidad ambiental del aire,
    organizando instrumentos nacionales y referencias internacionales en una interfaz de consulta.</p>
    <h3 style="color:#26c6f4">Institución</h3>
    <p>Universidad Nacional de Moquegua · Facultad de Ingeniería y Arquitectura · Escuela Profesional de Ingeniería Ambiental.</p>
    <h3 style="color:#26c6f4">Equipo de desarrollo</h3>
    <p>Estudiantes de Ingeniería Ambiental – UNAM.</p>
    </div>""",unsafe_allow_html=True)
    st.markdown('<div class="warning-strip">Aviso: NORMAMB es una herramienta de consulta académica. No sustituye la revisión del diario oficial, los portales de las autoridades competentes ni el asesoramiento legal. Comprueba vigencia, modificatorias, ámbito de aplicación, método y periodo de promedio.</div>',unsafe_allow_html=True)

st.markdown("---")
st.caption("NORMAMB · Plataforma académica de consulta ambiental · Verifica siempre la fuente oficial antes de tomar decisiones.")
