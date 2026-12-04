# Agente inteligente de análisis de ventas

Chatbot en español construido con **Streamlit, LangGraph, LangChain, Gemini y MCP**.
Interpreta solicitudes en lenguaje natural, genera consultas de solo lectura, obtiene
los datos de PostgreSQL mediante el servidor MCP de PostgreSQL y presenta resultados
en tablas, gráficos interactivos y archivos CSV.

## Arquitectura

- `app/main.py`: interfaz de chat, tablas, gráficos Plotly y descarga/exportación CSV.
- `app/agent.py`: grafo LangGraph, interpretación estructurada con Gemini y ejecución MCP.
- `@modelcontextprotocol/server-postgres`: conector MCP que ejecuta las consultas contra
  la base de datos. La app no abre una conexión SQL directa.
- `data/ventas.csv`, `create_table.sql`, `load_data.sql`: datos y esquema de ejemplo.
- `exports/`: carpeta local donde quedan los CSV generados; está ignorada por Git.

El modelo predeterminado es `gemini-3.5-flash-lite`, seleccionado por su bajo costo.
El modelo decide, a partir del significado de la conversación, si corresponde una
tabla, un gráfico y/o una exportación; no depende de buscar palabras clave fijas.
Se puede cambiar con `GEMINI_MODEL`.

## Requisitos

- Docker y Docker Compose (recomendado: ejecutan PostgreSQL y la app).
- Una API key de Google AI Studio.
- Para ejecutar Streamlit directamente en el equipo: Python 3.12+, Node.js y npm
  (el proceso MCP se lanza con `npx`).

## Configuración y ejecución con Docker

1. Copia `.env.example` a `.env` y asigna tu clave:

   ```env
   API_KEY=tu_clave_de_google_ai_studio
   ```

   No compartas ni subas `.env` al repositorio. Si ya tienes una variable `API_KEY`
   definida, puedes conservarla.

2. Inicia la base de datos y Streamlit:

   ```bash
   docker compose up --build
   ```

   La primera inicialización carga automáticamente `data/ventas.csv` en PostgreSQL.
   Abre <http://localhost:8501>. Si cambias el CSV después de inicializar el volumen,
   tendrás que reiniciar la base con un volumen nuevo para volver a ejecutar los
   scripts de inicialización.

3. Usa **“Probar conexión MCP + PostgreSQL”** en la barra lateral. La comprobación
   ejecuta `SELECT COUNT(*) FROM ventas` mediante el mismo conector MCP de la app.

## Ejecución local (sin Docker para Streamlit)

Arranca primero PostgreSQL y configura en `.env` `DB_HOST`, `DB_PORT`, `DB_NAME`,
`DB_USER` y `DB_PASSWORD` con sus valores locales.

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/main.py
```

También se requiere Node.js/npm para que `npx` inicie el servidor MCP. El servidor
recibe la cadena de conexión a PostgreSQL desde la configuración de la app.

## Pruebas de uso

Escribe las preguntas en el chat; ejemplos:

- `Top 5 productos más vendidos en Medellín`
- `Guarda las ventas por vendedor en un archivo CSV`
- `Quién fue el vendedor con más ventas en Bogotá`

Las respuestas incluyen una tabla cuando hay resultados y gráficos si el modelo
interpreta que son útiles o solicitados. Los CSV se escriben en `exports/` y aparecen
con un botón de descarga en la conversación. La consulta SQL generada se puede revisar
en el desplegable **“Ver consulta SQL generada”**.

## Seguridad y solución de problemas

- El SQL se valida antes de llegar al conector: solo se acepta una sentencia `SELECT`
  que lea de `ventas`; escrituras, comentarios y múltiples sentencias se rechazan.
- Si falla Gemini, revisa `API_KEY` (también se aceptan `GOOGLE_API_KEY` y
  `GEMINI_API_KEY`). Si falla MCP, confirma que PostgreSQL esté saludable, que el
  contenedor pueda acceder a npm y que las variables `DB_*` coincidan.
- No se incluye una clave real en el proyecto. Los archivos `.env` y `exports/` están
  excluidos por `.gitignore`.
- El paquete `@modelcontextprotocol/server-postgres` usado en este taller está archivado
  y npm muestra una advertencia de que ya no recibe mantenimiento. Es adecuado para la
  práctica local, pero conviene sustituirlo por un servidor MCP PostgreSQL mantenido
  antes de usar datos o credenciales de producción.
