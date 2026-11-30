import base64
import html
import os
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# -------------------------------------------------------------------
# NORMAMB | Portal académico de consulta del marco normativo ambiental
# -------------------------------------------------------------------
st.set_page_config(
    page_title="NORMAMB | Marco Normativo Ambiental",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "catalogo_normativo.csv"

PALETTE = {
    "navy": "#071B2B",
    "navy2": "#0D2940",
    "card": "#123653",
    "cyan": "#28C7E8",
    "blue": "#0877F9",
    "text": "#F4F8FC",
    "muted": "#B7C8D8",
}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root { color-scheme: dark; }
html, body, [class*="css"] { font-family: Inter, sans-serif; }
.stApp {
  background:
    radial-gradient(circle at 88% 0%, rgba(0,155,210,.18), transparent 32%),
    linear-gradient(145deg, #071827 0%, #0b2740 52%, #0b1d30 100%);
  color: #f4f8fc;
}
.block-container { padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1450px; }
[data-testid="stSidebar"] { background: #081d30; border-right: 1px solid #244763; }
.hero {
  padding: clamp(1.5rem, 4vw, 3.2rem);
  border-radius: 26px;
  background: linear-gradient(115deg, #0757c9 0%, #087bc9 48%, #09a7bd 100%);
  border: 1px solid rgba(255,255,255,.18);
  box-shadow: 0 18px 50px rgba(0,0,0,.22);
  margin-bottom: 1.5rem;
}
.hero h1 { color: white; font-size: clamp(2.1rem, 5vw, 3.7rem); font-weight: 800; margin: 0; letter-spacing: -.04em; }
.hero p { color: #effaff; font-size: 1.04rem; margin: .65rem 0 0; }
.eyebrow { text-transform: uppercase; letter-spacing: .14em; font-size: .72rem; font-weight: 800; color: #c9f6ff; }
.section-title { color: #36d2f2; font-size: clamp(1.35rem, 3vw, 1.8rem); font-weight: 800; margin: 1.2rem 0 .25rem; }
.section-sub { color: #b7c8d8; margin: 0 0 1rem; }
.metric {
  background: linear-gradient(145deg, rgba(18,54,83,.96), rgba(12,39,62,.96));
  border: 1px solid #285777; border-radius: 17px; padding: 1rem 1.15rem;
  min-height: 105px; box-shadow: 0 8px 24px rgba(0,0,0,.12);
}
.metric .num { font-size: 1.9rem; font-weight: 800; color: white; }
.metric .lab { font-size: .82rem; color: #b9d0e2; }
.doc-card {
  background: linear-gradient(145deg, #123653, #0e2c46);
  border: 1px solid #2b5b7a; border-left: 5px solid #0877f9;
  border-radius: 18px; padding: 1.2rem; margin: .45rem 0 .85rem;
  box-shadow: 0 10px 26px rgba(0,0,0,.14);
}
.doc-card h3 { color: white; font-size: 1.16rem; margin: .3rem 0 .8rem; line-height: 1.35; }
.doc-card p { color: #d7e5f1; line-height: 1.65; margin: .4rem 0; }
.tag {
 display:inline-block; background:#0aa8c4; color:#05263b; border-radius:9px;
 padding:.35rem .7rem; font-size:.72rem; font-weight:800; letter-spacing:.04em;
}
.meta { color:#b9cede; font-size:.84rem; }
.team-card {
 background: linear-gradient(145deg,#123653,#0d2940);
 border:1px solid #2b5b7a; border-radius:16px; padding:1.1rem;
 min-height:110px; box-shadow:0 8px 22px rgba(0,0,0,.12);
}
.team-role { color:#42d2ee; font-size:.75rem; font-weight:800; letter-spacing:.1em; text-transform:uppercase; }
.team-name { color:white; font-weight:700; font-size:1rem; margin-top:.35rem; line-height:1.4; }
.timeline-year { background:linear-gradient(120deg,#0877f9,#09a8bd); color:white; font-weight:800; padding:.55rem .85rem; border-radius:11px; display:inline-block; }
div[data-testid="stExpander"] {
 border:1px solid #2b5b7a !important; border-radius:15px !important;
 background:rgba(15,47,73,.72) !important; overflow:hidden;
}
div[data-testid="stExpander"] summary { color:white !important; font-weight:700; }
.stButton>button, .stDownloadButton>button {
 border-radius:11px; border:1px solid #2674a5; font-weight:700;
 background:linear-gradient(110deg,#075fd6,#087fbd); color:white;
}
.stTextInput input, .stSelectbox div[data-baseweb="select"] {
 background:#102f49 !important; color:white !important; border-radius:11px !important;
}
hr { border-color:#2b526d !important; }
footer {visibility:hidden;}
@media(max-width:700px) {
 .block-container { padding-left: .85rem; padding-right: .85rem; }
 .hero { border-radius:18px; }
 .doc-card { padding:1rem; }
}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_catalog():
    if not DATA_FILE.exists():
        return pd.DataFrame()
    df = pd.read_csv(DATA_FILE, encoding="utf-8-sig")
    df["año_num"] = pd.to_numeric(df["año"], errors="coerce")
    for col in ["categoria", "titulo", "entidad", "descripcion", "archivo", "tipo", "estado"]:
        df[col] = df[col].fillna("").astype(str)
    return df


@st.cache_data(show_spinner="Preparando documento para visualización…")
def read_pdf_b64(path_string):
    p = (ROOT / path_string).resolve()
    if not p.exists() or ROOT.resolve() not in p.parents:
        return None
    return base64.b64encode(p.read_bytes()).decode("ascii")


def show_pdf(path_string, title):
    encoded = read_pdf_b64(path_string)
    if not encoded:
        st.error("No se encontró el archivo PDF en el paquete de NORMAMB.")
        return
    st.caption("Documento original proporcionado para esta plataforma. En celulares, la carga puede tardar según el tamaño del PDF.")
    pdf_html = f"""
    <div style="width:100%;height: min(82vh, 900px);min-height:520px;background:#0b1d30;border:1px solid #315c79;border-radius:14px;overflow:hidden">
      <iframe title="{html.escape(title)}" src="data:application/pdf;base64,{encoded}"
        width="100%" height="100%" style="border:0;background:#fff" loading="lazy"></iframe>
    </div>
    """
    components.html(pdf_html, height=850, scrolling=False)
    p = ROOT / path_string
    st.download_button(
        "⬇️ Descargar documento PDF",
        data=p.read_bytes(),
        file_name=p.name,
        mime="application/pdf",
        key="download_" + str(abs(hash(path_string))),
        use_container_width=True,
    )


def card_for(row, idx):
    title = row["titulo"]
    typ = row["tipo"]
    year = str(int(row["año_num"])) if pd.notna(row["año_num"]) else "Año no indicado"
    st.markdown(f"""
    <div class="doc-card">
      <span class="tag">{html.escape(row['categoria'])}</span>
      <h3>{html.escape(title)}</h3>
      <p>{html.escape(row['descripcion'])}</p>
      <div class="meta">🏛️ {html.escape(row['entidad'])} &nbsp; · &nbsp; 📅 {year}</div>
      <div class="meta" style="margin-top:.35rem">📄 {typ} &nbsp; · &nbsp; {html.escape(row['estado'])}</div>
    </div>
    """, unsafe_allow_html=True)
    with st.expander("📖 Ver ficha y documento", expanded=False):
        a, b = st.columns([1, 1])
        with a:
            st.markdown("**Categoría**")
            st.write(row["categoria"])
            st.markdown("**Entidad responsable**")
            st.write(row["entidad"])
        with b:
            st.markdown("**Año indicado en el archivo**")
            st.write(year)
            st.markdown("**Estado de verificación**")
            st.write(row["estado"])
        st.markdown("**Descripción**")
        st.write(row["descripcion"])
        st.info("La inclusión en el catálogo no certifica por sí sola la vigencia jurídica. Verifica modificaciones, derogaciones y anexos en la fuente oficial antes de aplicar la norma.")
        if typ.upper() == "PDF":
            show_pdf(row["archivo"], title)
        elif typ.upper() == "HTML":
            p = ROOT / row["archivo"]
            st.download_button("⬇️ Descargar copia HTML archivada", p.read_bytes(), file_name=p.name, mime="text/html", key=f"html_{idx}")
            st.markdown("Consulta la tabla oficial de EPA: [NAAQS Table – US EPA](https://www.epa.gov/criteria-air-pollutants/naaqs-table).")


df = load_catalog()
if df.empty:
    st.error("No se encontró data/catalogo_normativo.csv. Revisa que la carpeta data esté junto a app.py.")
    st.stop()

# Header / hero
st.markdown("""
<div class="hero">
  <div class="eyebrow">Plataforma académica · Perú</div>
  <h1>🌎 NORMAMB</h1>
  <p>Sistema integral de consulta del marco normativo ambiental</p>
  <p style="font-size:.88rem;margin-top:1.1rem">ECA · LMP · Leyes · Protocolos · Normas técnicas · Referencias internacionales · Evolución normativa</p>
</div>
""", unsafe_allow_html=True)

total = len(df)
pdf_count = int((df["tipo"].str.upper() == "PDF").sum())
year_values = df["año_num"].dropna()
first_year = int(year_values.min()) if len(year_values) else "—"
last_year = int(year_values.max()) if len(year_values) else "—"

m1, m2, m3, m4 = st.columns(4)
for col, number, label in [
    (m1, total, "Documentos incorporados"),
    (m2, pdf_count, "Documentos PDF"),
    (m3, first_year, "Año más antiguo identificado"),
    (m4, last_year, "Año más reciente identificado"),
]:
    col.markdown(f'<div class="metric"><div class="num">{number}</div><div class="lab">{label}</div></div>', unsafe_allow_html=True)

st.markdown('<div class="section-title">Explora el marco normativo</div>', unsafe_allow_html=True)
st.markdown('<p class="section-sub">Selecciona una sección, busca por palabra clave y abre cada ficha para consultar el documento dentro de NORMAMB.</p>', unsafe_allow_html=True)

categories = {
    "Inicio": "Vista general del catálogo",
    "ECA": "Estándares de Calidad Ambiental",
    "LMP": "Límites Máximos Permisibles",
    "LEYES": "Leyes marco y de salud",
    "PROTOCOLOS": "Protocolos de monitoreo",
    "NTP": "Normas Técnicas Peruanas",
    "ORDENANZA MUNICIPAL": "Normativa municipal",
    "RESOLUCIÓN MINISTERIAL": "Resoluciones ministeriales",
    "INTERNACIONAL": "Referencias y estándares internacionales",
    "Línea de tiempo": "Evolución cronológica de los documentos",
    "Equipo": "Docente e integrantes",
}
nav_items = list(categories.keys())
if "section" not in st.session_state:
    st.session_state.section = "Inicio"

# Sidebar nav, mobile uses select
with st.sidebar:
    st.markdown("## 🌎 NORMAMB")
    st.caption("Portal de normativa ambiental")
    st.markdown("---")
    selected = st.radio("SECCIONES", nav_items, index=nav_items.index(st.session_state.section), key="nav_radio")
    st.session_state.section = selected
    st.markdown("---")
    st.caption("Catálogo construido a partir de los documentos entregados para el proyecto académico.")
    st.caption("Verifica siempre la vigencia en la fuente oficial.")

section = st.session_state.section

if section == "Inicio":
    st.markdown("### 📚 Biblioteca normativa")
    st.write("Consulta los documentos incorporados, clasificados por materia. Cada recuadro despliega su ficha y el visor del archivo original.")
    cols = st.columns(3)
    for i, cat in enumerate(["ECA", "LMP", "LEYES"]):
        count = int((df["categoria"] == cat).sum())
        cols[i].markdown(f'<div class="metric"><div class="num">{count}</div><div class="lab">{categories[cat]}</div></div>', unsafe_allow_html=True)
    st.markdown("### 🔎 Búsqueda rápida")
    q = st.text_input("Buscar norma, contaminante, entidad o tema", placeholder="Ej.: PM2.5, vehículos, cemento, OMS…", key="home_search")
    view = df.copy()
    if q:
        mask = view.astype(str).apply(lambda c: c.str.contains(q, case=False, na=False)).any(axis=1)
        view = view[mask]
    st.caption(f"{len(view)} documento(s) encontrados")
    for idx, row in view.iterrows():
        card_for(row, idx)

elif section == "Línea de tiempo":
    st.markdown('<div class="section-title">🕒 Evolución documental</div>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">Orden cronológico según el año identificable en el título o en la información básica del documento. No representa por sí solo una declaración de vigencia.</p>', unsafe_allow_html=True)
    timeline = df.dropna(subset=["año_num"]).sort_values(["año_num", "titulo"])
    if timeline.empty:
        st.info("No hay años identificables en el catálogo.")
    else:
        for year, group in timeline.groupby("año_num", sort=True):
            st.markdown(f'<span class="timeline-year">{int(year)}</span>', unsafe_allow_html=True)
            for idx, row in group.iterrows():
                card_for(row, idx)
    missing = df[df["año_num"].isna()]
    if not missing.empty:
        with st.expander(f"Documentos sin año identificado ({len(missing)})"):
            for idx, row in missing.iterrows():
                card_for(row, idx)

elif section == "Equipo":
    st.markdown('<div class="section-title">👥 Equipo académico</div>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">Desarrollo y recopilación de información para la plataforma NORMAMB.</p>', unsafe_allow_html=True)
    st.markdown("#### Docente")
    st.markdown("""
    <div class="team-card">
      <div class="team-role">Docente responsable</div>
      <div class="team-name">VALERIANO ZAPANA, JOSE ANTONIO</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("#### Integrantes")
    names = [
        "CORDERO CONDORI, BERLY SHIRO JOSHUA",
        "CHAPOÑAN SIESQUEN, CESAR ANTHONY",
        "HUALLPA LIMA, OLENKA FIORELA",
        "PALOMINO APAZA, ANDERSON JOEL ESMIT",
        "YUPANQUI RAMOS, GUSTAVO FERNANDO",
    ]
    team_cols = st.columns(2)
    for i, name in enumerate(names):
        team_cols[i % 2].markdown(f"""
        <div class="team-card">
          <div class="team-role">Integrante {i+1}</div>
          <div class="team-name">{html.escape(name)}</div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("---")
    st.caption("NORMAMB · Plataforma académica de consulta ambiental")

else:
    st.markdown(f'<div class="section-title">{section}</div>', unsafe_allow_html=True)
    st.markdown(f'<p class="section-sub">{categories.get(section, "Documentos clasificados")}</p>', unsafe_allow_html=True)
    view = df[df["categoria"].str.upper() == section.upper()].copy()
    if section == "INTERNACIONAL":
        view = df[df["categoria"].str.upper() == "INTERNACIONAL"].copy()
    if view.empty:
        st.info("Todavía no hay documentos cargados en esta categoría.")
    else:
        a, b = st.columns([2, 1])
        with a:
            q = st.text_input("Filtrar documentos", placeholder="Buscar por título, entidad o contenido…", key=f"q_{section}")
        with b:
            years = sorted([int(y) for y in view["año_num"].dropna().unique()])
            selected_year = st.selectbox("Año", ["Todos"] + years, key=f"year_{section}")
        if q:
            mask = view.astype(str).apply(lambda c: c.str.contains(q, case=False, na=False)).any(axis=1)
            view = view[mask]
        if selected_year != "Todos":
            view = view[view["año_num"] == selected_year]
        st.caption(f"{len(view)} documento(s) en esta sección")
        for idx, row in view.sort_values(["año_num", "titulo"], na_position="last").iterrows():
            card_for(row, idx)

st.markdown("---")
st.markdown("""
<div style="text-align:center;color:#9eb4c7;padding:1rem 0 .5rem">
  <strong style="color:#dceaf5">NORMAMB</strong> · Plataforma académica de consulta ambiental<br>
  <small>Los documentos se incorporan como material de consulta. Comprueba la publicación oficial, vigencia y modificatorias antes de tomar decisiones técnicas o legales.</small>
</div>
""", unsafe_allow_html=True)
