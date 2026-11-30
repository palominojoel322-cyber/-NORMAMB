# NORMAMB — Portal de consulta del marco normativo ambiental

Aplicación académica construida con Streamlit. Incluye el conjunto de documentos suministrados en `PAGINA WEB/`, un catálogo CSV y fichas interactivas con visor PDF integrado.

## Estructura

- `app.py`: aplicación principal.
- `requirements.txt`: dependencias.
- `data/catalogo_normativo.csv`: índice de documentos y metadatos.
- `PAGINA WEB/`: documentos PDF, copia HTML de EPA y recursos archivados asociados.

## Ejecutar localmente

1. Instalar Python 3.10 o superior.
2. Abrir una terminal en esta carpeta.
3. Ejecutar `pip install -r requirements.txt`.
4. Ejecutar `streamlit run app.py`.

## Publicar en Streamlit Community Cloud

1. Subir todos los archivos y carpetas de este proyecto a un repositorio GitHub.
2. En Streamlit Community Cloud, seleccionar ese repositorio.
3. Elegir la rama principal y establecer `app.py` como archivo principal.
4. Desplegar.

## Contenido del archivo entregado

El catálogo se generó a partir de los documentos incluidos en el ZIP proporcionado. Los años que aparecen en el catálogo se extraen del título o de datos básicos reconocibles; cuando no hay un año identificable se deja vacío. Las descripciones resumen el tipo y alcance que indica el nombre o contenido inicial del documento, no sustituyen una revisión legal completa.

## Importante

La aplicación no declara automáticamente que una norma está vigente. Antes de utilizar una disposición en un informe, expediente o decisión técnica, comprobar el texto oficial, anexos, modificaciones, derogaciones y ámbito de aplicación en la entidad competente.

El visor PDF se carga dentro de la ficha. Los documentos grandes pueden tardar en abrir, especialmente en teléfonos o conexiones lentas. También se ofrece descarga del documento original.
