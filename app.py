from pathlib import Path
from datetime import date
import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# NORMAMB | Sistema Integral de Consulta del Marco Normativo
# La aplicación presenta los registros existentes en data/normas.csv.
# No reemplaza la verificación de las normas en sus fuentes oficiales.
# ============================================================

st.set_page_config(
    page_title="NORMAMB | Marco Normativo Ambiental",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parent
CSV_PATH = ROOT / "data" / "normas.csv"

COLUMNAS = [
    "categoria", "nombre", "norma", "anio", "contaminante", "valor",
    "unidad", "periodo", "entidad", "enlace", "descripcion", "estado"
]

MENU = [
    "🏠 Inicio",
    "📑 Estándares ECA",
    "🏭 Límites LMP",
    "📘 Protocolos",
    "📐 Lineamientos",
    "⚖️ Control de emisiones",
    "🌐 Internacional",
    "📊 Estadísticas",
    "🔎 Buscador normativo",
    "ℹ️ Información",
]

CATEGORIAS = {
    "📑 Estándares ECA": "ECA",
    "🏭 Límites LMP": "LMP",
    "📘 Protocolos": "Protocolos",
    "📐 Lineamientos": "Lineamientos",
    "⚖️ Control de emisiones": "Control de emisiones",
    "🌐 Internacional": "Internacional",
}


# -------------------- Estilos --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
:root {
  --navy:#071827; --panel:#102b43; --blue:#087fd1;
  --cyan:#22d3ee; --muted:#a9bfd2;
}
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp {
  background: radial-gradient(circle at 78% 0%, #123b5b 0, #0a2034 43%, #071827 100%);
  color:#eef6ff;
}
[data-testid="stSidebar"] {
  background:linear-gradient(180deg,#081b2c,#0d2b43);
  border-right:1px solid #24445d;
}
[data-testid="stSidebar"] * { color:#e8f3ff; }
.block-container { padding-top:1.35rem; padding-bottom:3rem; max-width:1500px; }
.hero {
  background:linear-gradient(115deg,#0754c7,#087fd1 58%,#0aa5c2);
  border:1px solid #2c9ce8; border-radius:22px;
  padding:32px 36px; margin-bottom:24px;
  box-shadow:0 18px 55px #00172d80;
}
.hero h1 {
  font-family:'Manrope',sans-serif; font-size:clamp(2rem,4vw,3.1rem);
  font-weight:800; color:white; margin:0; letter-spacing:-1px;
}
.hero p { color:#e2f2ff; font-size:1.05rem; margin:10px 0 0; }
.hero small { color:#d0e8ff; }
.section-title {
  color:#26c6f4; font-family:'Manrope',sans-serif;
  font-weight:800; font-size:1.6rem; margin:1.1rem 0 .3rem;
}
.subtle { color:#a9bfd2; }
.panel {
  background:linear-gradient(145deg,#123653,#10283f);
  border:1px solid #28506d; border-radius:16px;
  padding:21px; box-shadow:0 10px 28px #00132355;
}
.metric-card {
  background:linear-gradient(145deg,#123b56,#10283d);
  border:1px solid #2b5977; border-radius:15px;
  padding:17px; min-height:112px;
}
.metric-label { color:#aac3d8; font-size:.88rem; }
.metric-value { font-family:'Manrope'; font-size:2rem; font-weight:800; color:#fff; }
.metric-note { color:#8ddcf3; font-size:.82rem; }
.warning-strip {
  background:#3b2d12; border:1px solid #86611b;
  border-radius:12px; padding:14px 17px; color:#ffedbd;
}
.info-strip {
  background:#0c352d; border:1px solid #17634e;
  border-radius:12px; padding:14px 17px; color:#d8fff0;
}
.stButton>button {
  border-radius:10px; border:1px solid #2777b8;
  background:#103e69; color:#f4faff; font-weight:700;
}
.stButton>button:hover { background:#1767a6; border-color:#36b4ed; color:white; }
a { color:#67d7ff !important; }
[data-testid="stDataFrame"] { border:1px solid #28506d; border-radius:12px; }
hr { border-color:#294a62; }
</style>
""", unsafe_allow_html=True)


# -------------------- Datos --------------------
@st.cache_data
def cargar_datos(ruta, ultima_modificacion):
    try:
        datos = pd.read_csv(ruta, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    except UnicodeDecodeError:
        datos = pd.read_csv(ruta, dtype=str, keep_default_na=False, encoding="latin-1")
    except Exception:
        return pd.DataFrame(columns=COLUMNAS)

    for col in COLUMNAS:
        if col not in datos.columns:
            datos[col] = ""
    datos = datos[COLUMNAS].copy()
    datos["valor_num"] = pd.to_numeric(
        datos["valor"].astype(str).str.replace(",", ".", regex=False),
        errors="coerce"
    )
    datos["anio_num"] = pd.to_numeric(datos["anio"], errors="coerce")
    return datos


if CSV_PATH.exists():
    df = cargar_datos(str(CSV_PATH), CSV_PATH.stat().st_mtime)
else:
    df = pd.DataFrame(columns=COLUMNAS + ["valor_num", "anio_num"])


def titulo(texto, subtitulo=None):
    st.markdown(f'<div class="section-title">{texto}</div>', unsafe_allow_html=True)
    if subtitulo:
        st.markdown(f'<div class="subtle">{subtitulo}</div>', unsafe_allow_html=True)


def tarjeta_metrica(etiqueta, valor, nota=""):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{etiqueta}</div>'
        f'<div class="metric-value">{valor}</div><div class="metric-note">{nota}</div></div>',
        unsafe_allow_html=True
    )


def mostrar_tabla(datos):
    columnas_visibles = [c for c in COLUMNAS if c in datos.columns]
    st.dataframe(
        datos[columnas_visibles],
        use_container_width=True,
        hide_index=True,
        column_config={
            "enlace": st.column_config.LinkColumn("Fuente oficial / documento"),
            "valor": st.column_config.TextColumn("Valor"),
        },
    )


def filtrar_catalogo(datos, clave):
    vista = datos.copy()
    c1, c2, c3 = st.columns(3)
    contaminantes = sorted(x for x in vista["contaminante"].unique() if str(x).strip())
    anios = sorted((x for x in vista["anio"].unique() if str(x).strip()), reverse=True)
    entidades = sorted(x for x in vista["entidad"].unique() if str(x).strip())

    with c1:
        filtro_cont = st.selectbox("Contaminante", ["Todos"] + contaminantes, key=f"{clave}_cont")
    with c2:
        filtro_anio = st.selectbox("Año", ["Todos"] + anios, key=f"{clave}_anio")
    with c3:
        filtro_entidad = st.selectbox("Entidad", ["Todas"] + entidades, key=f"{clave}_ent")

    if filtro_cont != "Todos":
        vista = vista[vista["contaminante"] == filtro_cont]
    if filtro_anio != "Todos":
        vista = vista[vista["anio"] == filtro_anio]
    if filtro_entidad != "Todas":
        vista = vista[vista["entidad"] == filtro_entidad]
    return vista


# -------------------- Barra lateral --------------------
with st.sidebar:
    st.markdown("## 🌎 NORMAMB")
    st.caption("Plataforma de consulta ambiental")
    st.markdown("---")
    st.markdown("### 🔎 Búsqueda rápida")
    busqueda_rapida = st.text_input(
        "Buscar normativa",
        placeholder="Ej.: PM2.5, ECA, D.S. 003...",
        label_visibility="visible"
    )
    st.markdown("---")
    seccion = st.radio("SECCIONES", MENU, label_visibility="visible")
    st.markdown("---")
    st.markdown("### 📌 Información")
    st.caption("Repositorio de consulta y apoyo académico.")
    st.caption(f"Interfaz consultada: {date.today().strftime('%d/%m/%Y')}")
    st.caption("Comprueba siempre la vigencia en la fuente oficial.")


# -------------------- Encabezado --------------------
st.markdown("""
<div class="hero">
  <h1>🌎 NORMAMB</h1>
  <p>Sistema Integral de Consulta del Marco Normativo Ambiental</p>
  <hr style="border-color:#ffffff45">
  <small>Estándares ambientales · Límites permisibles · Protocolos · Lineamientos · Referencias internacionales</small>
</div>
""", unsafe_allow_html=True)


# -------------------- Búsqueda rápida --------------------
if busqueda_rapida.strip():
    q = busqueda_rapida.strip()
    mascara = df[COLUMNAS].astype(str).apply(
        lambda columna: columna.str.contains(q, case=False, na=False, regex=False)
    ).any(axis=1)
    resultados = df[mascara]
    titulo("🔎 Resultados de búsqueda", f"Coincidencias para: {q}")
    st.write(f"Registros encontrados: **{len(resultados)}**")
    if resultados.empty:
        st.info("No se encontraron coincidencias. Prueba con otro término.")
    else:
        mostrar_tabla(resultados)
    st.stop()


# -------------------- Inicio --------------------
if seccion == "🏠 Inicio":
    titulo(
        "📊 Sistema de Información sobre Calidad Ambiental en el Perú",
        "Consulta, organiza y compara los instrumentos incluidos en el catálogo."
    )
    st.markdown("""
    <div class="panel">
      <h3 style="color:white;margin-top:0">Consulta normativa en un solo lugar</h3>
      <p style="color:#b9cddd">
      Explora los registros de Estándares de Calidad Ambiental (ECA), Límites Máximos
      Permisibles (LMP), protocolos, lineamientos, control de emisiones y referencias
      internacionales. Utiliza los filtros para localizar documentos y parámetros.
      </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        tarjeta_metrica("Registros en catálogo", len(df), "Filas cargadas desde normas.csv")
    with m2:
        tarjeta_metrica("Categorías", df["categoria"].replace("", pd.NA).nunique(), "Clasificación documental")
    with m3:
        tarjeta_metrica("Contaminantes", df["contaminante"].replace("", pd.NA).nunique(), "Variables registradas")
    with m4:
        tarjeta_metrica("Años identificados", df["anio"].replace("", pd.NA).nunique(), "Años consignados en el catálogo")

    titulo("📂 Explora el marco normativo")
    tarjetas = [
        ("📑", "Estándares ECA", "Estándares de Calidad Ambiental"),
        ("🏭", "Límites LMP", "Límites Máximos Permisibles"),
        ("📘", "Protocolos", "Procedimientos de monitoreo"),
        ("📐", "Lineamientos", "Guías y criterios técnicos"),
        ("⚖️", "Control de emisiones", "Marco legal y control"),
        ("🌐", "Internacional", "Referencias de otros organismos"),
    ]
    cols = st.columns(3)
    for i, (emoji, nombre, descripcion) in enumerate(tarjetas):
        with cols[i % 3]:
            st.markdown(
                f'<div class="panel" style="min-height:130px;margin-bottom:12px">'
                f'<div style="font-size:1.8rem">{emoji}</div>'
                f'<h3 style="color:#26c6f4">{nombre}</h3>'
                f'<div style="color:#dceafa">{descripcion}</div></div>',
                unsafe_allow_html=True
            )

    if not df.empty:
        titulo("📈 Registros por categoría", "Distribución calculada directamente desde el archivo normas.csv.")
        conteo = df.groupby("categoria").size().reset_index(name="Registros")
        graf = px.bar(conteo, x="categoria", y="Registros", text="Registros")
        graf.update_layout(
            height=360, paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)", font_color="#eaf4ff",
            xaxis_title="", yaxis_title="Cantidad de registros"
        )
        st.plotly_chart(graf, use_container_width=True)

        # Comparación solamente cuando existe el mismo contaminante y periodo
        # en las categorías ECA e Internacional. No se inventan valores.
        eca = df[df["categoria"].str.casefold() == "eca"]
        internacional = df[df["categoria"].str.casefold() == "internacional"]
        comparacion = eca.merge(
            internacional,
            on=["contaminante", "periodo", "unidad"],
            suffixes=("_ECA", "_INT")
        )
        comparacion = comparacion.dropna(subset=["valor_num_ECA", "valor_num_INT"])
        if not comparacion.empty:
            titulo("⚖️ Comparación de registros ECA y referencias internacionales",
                   "Solo se muestran pares con el mismo contaminante, periodo y unidad.")
            comparacion["etiqueta"] = comparacion["contaminante"] + " · " + comparacion["periodo"]
            comp = comparacion[["etiqueta", "valor_num_ECA", "valor_num_INT"]].melt(
                id_vars="etiqueta", var_name="Referencia", value_name="Valor"
            )
            comp["Referencia"] = comp["Referencia"].map({
                "valor_num_ECA": "ECA (catálogo)",
                "valor_num_INT": "Internacional (catálogo)"
            })
            graf_comp = px.bar(comp, x="etiqueta", y="Valor", color="Referencia", barmode="group")
            graf_comp.update_layout(
                height=390, paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)", font_color="#eaf4ff",
                xaxis_title="", yaxis_title="Valor registrado"
            )
            st.plotly_chart(graf_comp, use_container_width=True)

    st.markdown(
        '<div class="warning-strip">⚠️ Importante: el catálogo contiene registros de referencia. '
        'Antes de utilizar un valor en un informe o decisión técnica, verifica el anexo, '
        'la unidad, el periodo de promedio, el ámbito de aplicación, la vigencia y las '
        'modificatorias en la publicación oficial.</div>',
        unsafe_allow_html=True
    )
    titulo("🎓 Contexto institucional")
    st.markdown("""
    <div class="panel">
      <b>Universidad Nacional de Moquegua</b><br>
      Facultad de Ingeniería y Arquitectura · Escuela Profesional de Ingeniería Ambiental.
      <hr>
      <b>Propósito:</b> herramienta académica para organizar y consultar información
      del marco normativo ambiental.
    </div>
    """, unsafe_allow_html=True)


# -------------------- Secciones documentales --------------------
elif seccion in CATEGORIAS:
    categoria = CATEGORIAS[seccion]
    titulo(seccion, "Catálogo documental. Revisa la fuente oficial y sus modificatorias.")
    subconjunto = df[df["categoria"].str.casefold() == categoria.casefold()].copy()

    if subconjunto.empty:
        st.info(
            f"Aún no hay registros clasificados como {categoria} en data/normas.csv. "
            "La sección está habilitada, pero necesita que se incorporen documentos."
        )
    else:
        vista = filtrar_catalogo(subconjunto, categoria)
        st.write(f"**{len(vista)}** registro(s) coinciden con los filtros.")
        mostrar_tabla(vista)

        titulo("📄 Fichas de consulta")
        for indice, fila in vista.iterrows():
            nombre = fila.get("nombre", "") or "Documento sin nombre"
            norma = fila.get("norma", "")
            with st.expander(f"{nombre} · {norma}"):
                if fila.get("descripcion", "").strip():
                    st.write(fila["descripcion"])
                datos_ficha = {
                    "Año": fila.get("anio", ""),
                    "Contaminante": fila.get("contaminante", ""),
                    "Valor": fila.get("valor", ""),
                    "Unidad": fila.get("unidad", ""),
                    "Periodo": fila.get("periodo", ""),
                    "Entidad": fila.get("entidad", ""),
                    "Estado en catálogo": fila.get("estado", ""),
                }
                st.json(datos_ficha, expanded=False)
                if fila.get("enlace", "").startswith(("https://", "http://")):
                    st.link_button("🔗 Abrir fuente / documento", fila["enlace"])


# -------------------- Estadísticas --------------------
elif seccion == "📊 Estadísticas":
    titulo("📊 Estadísticas del catálogo",
           "Indicadores calculados únicamente con los registros cargados.")
    if df.empty:
        st.info("No hay datos para calcular estadísticas.")
    else:
        a, b, c = st.columns(3)
        a.metric("Documentos / registros", len(df))
        b.metric("Categorías", df["categoria"].replace("", pd.NA).nunique())
        c.metric("Años registrados", df["anio"].replace("", pd.NA).nunique())

        conteo = df.groupby("categoria").size().reset_index(name="Cantidad")
        fig = px.pie(conteo, names="categoria", values="Cantidad", hole=.5)
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#eaf4ff")
        st.plotly_chart(fig, use_container_width=True)

        por_anio = df[df["anio_num"].notna()].groupby("anio_num").size().reset_index(name="Registros")
        if not por_anio.empty:
            fig2 = px.bar(por_anio, x="anio_num", y="Registros", text="Registros")
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="#eaf4ff", xaxis_title="Año", yaxis_title="Registros"
            )
            st.plotly_chart(fig2, use_container_width=True)


# -------------------- Buscador avanzado --------------------
elif seccion == "🔎 Buscador normativo":
    titulo("🔎 Buscador normativo",
           "Busca por nombre, número de norma, contaminante, entidad, año o descripción.")
    consulta = st.text_input(
        "¿Qué normativa necesitas?",
        placeholder="Ej.: D.S. 003-2017-MINAM, PM10, monitoreo..."
    )
    if consulta.strip():
        mascara = df[COLUMNAS].astype(str).apply(
            lambda columna: columna.str.contains(
                consulta.strip(), case=False, na=False, regex=False
            )
        ).any(axis=1)
        resultados = df[mascara]
        st.write(f"Resultados encontrados: **{len(resultados)}**")
        if resultados.empty:
            st.info("No se encontraron resultados.")
        else:
            mostrar_tabla(resultados)
            st.download_button(
                "⬇️ Descargar resultados CSV",
                resultados[COLUMNAS].to_csv(index=False).encode("utf-8-sig"),
                file_name="resultados_normamb.csv",
                mime="text/csv"
            )
    if not df.empty:
        st.download_button(
            "⬇️ Descargar catálogo completo",
            df[COLUMNAS].to_csv(index=False).encode("utf-8-sig"),
            file_name="catalogo_normamb.csv",
            mime="text/csv"
        )


# -------------------- Información --------------------
elif seccion == "ℹ️ Información":
    titulo("ℹ️ Acerca de NORMAMB")
    st.markdown("""
    <div class="panel">
      <h3 style="color:#26c6f4">Propósito</h3>
      <p>Facilitar la consulta académica y técnica del marco normativo ambiental,
      mediante un catálogo organizado y herramientas de búsqueda y comparación.</p>
      <h3 style="color:#26c6f4">Institución</h3>
      <p>Universidad Nacional de Moquegua · Facultad de Ingeniería y Arquitectura ·
      Escuela Profesional de Ingeniería Ambiental.</p>
      <h3 style="color:#26c6f4">Contenido</h3>
      <p>La información visible depende de los registros incluidos en
      <code>data/normas.csv</code>. Una sección sin registros no contiene datos
      normativos cargados todavía.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(
        '<div class="warning-strip">Aviso: NORMAMB es una herramienta de consulta académica. '
        'No sustituye la revisión del diario oficial, los portales de las autoridades '
        'competentes ni el asesoramiento legal. Verifica vigencia, modificatorias, '
        'ámbito de aplicación, método y periodo de promedio.</div>',
        unsafe_allow_html=True
    )
    st.write("")
    st.download_button(
        "⬇️ Descargar catálogo de datos",
        df[COLUMNAS].to_csv(index=False).encode("utf-8-sig"),
        file_name="catalogo_normamb.csv",
        mime="text/csv"
    )


# -------------------- Pie de página --------------------
st.markdown("---")
st.caption(
    "NORMAMB · Plataforma académica de consulta ambiental · "
    "Verifica siempre la fuente oficial antes de tomar decisiones."
)
