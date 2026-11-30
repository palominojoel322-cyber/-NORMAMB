# NORMAMB – Sistema Integral de Consulta del Marco Normativo Ambiental

## Ejecutar localmente
1. Instala Python 3.10 o superior.
2. Abre una terminal dentro de esta carpeta.
3. Ejecuta: `pip install -r requirements.txt`
4. Ejecuta: `streamlit run app.py`

## Publicar en Streamlit Community Cloud
1. Sube el contenido de esta carpeta a tu repositorio GitHub.
2. En Streamlit, crea una aplicación desde ese repositorio.
3. Selecciona `app.py` como archivo principal.

## Estructura
- `app.py`: aplicación Streamlit.
- `requirements.txt`: dependencias.
- `data/normas.csv`: catálogo editable de normativa.

## Importante sobre los datos
Los gráficos comparativos iniciales reproducen los valores que se alcanzan a leer en las capturas de la versión anterior. Son referencias educativas y deben contrastarse con las normas vigentes y sus periodos de promedio antes de usarse en informes, trabajos o decisiones técnicas. No se deben interpretar como una base legal certificada.

Para añadir normas, edita `data/normas.csv` respetando las columnas existentes. Incluye enlaces oficiales y comprueba la vigencia y modificatorias.
