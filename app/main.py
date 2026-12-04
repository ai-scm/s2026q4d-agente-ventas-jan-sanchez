"""Interfaz conversacional Streamlit para el agente de ventas."""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

from app.agent import ask_sales_agent, run_mcp_query  # noqa: E402
from app.artifacts import save_csv  # noqa: E402

EXPORT_DIR = PROJECT_ROOT / "exports"

st.set_page_config(page_title="Agente de ventas", page_icon="📊", layout="wide")
st.title("📊 Agente inteligente de análisis de ventas")
st.caption(
    "Pregunta en español. El agente interpreta tu intención con Gemini, consulta "
    "PostgreSQL mediante MCP y puede presentar tablas, gráficos y archivos CSV."
)


def _run(coro):
    """Ejecuta la llamada asíncrona del agente desde Streamlit."""
    return asyncio.run(coro)


def _chart(rows: list[dict[str, Any]], analysis) -> None:
    frame = pd.DataFrame(rows)
    if frame.empty or len(frame.columns) < 2:
        return
    x = analysis.chart_x if analysis.chart_x in frame.columns else frame.columns[0]
    y = analysis.chart_y if analysis.chart_y in frame.columns else next(
        (column for column in frame.select_dtypes(include="number").columns if column != x),
        None,
    )
    if y is None:
        return
    chart_type = analysis.chart_type.lower()
    if chart_type == "line":
        figure = px.line(frame, x=x, y=y, markers=True)
    elif chart_type == "pie":
        figure = px.pie(frame, names=x, values=y)
    else:
        figure = px.bar(frame, x=x, y=y, text_auto=True)
    figure.update_layout(
        xaxis_title=x.replace("_", " ").title(),
        yaxis_title=y.replace("_", " ").title(),
        margin=dict(l=20, r=20, t=35, b=20),
    )
    st.plotly_chart(figure, use_container_width=True)


if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.subheader("Conexión")
    st.caption(f"Modelo: `{os.getenv('GEMINI_MODEL', 'gemini-2.5-flash-lite')}`")
    if st.button("🔌 Probar conexión MCP + PostgreSQL", use_container_width=True):
        try:
            result = _run(run_mcp_query("SELECT COUNT(*) AS total_registros FROM ventas"))
            count = result[0].get("total_registros", "?") if result else "0"
            st.success(f"MCP conectado. Registros en ventas: {count}")
        except Exception as exc:
            st.error(f"No fue posible conectar: {exc}")
    st.divider()
    st.markdown("**Ejemplos**")
    st.markdown(
        "- Top 5 productos más vendidos en Medellín\n"
        "- Vendedor con más ventas en Bogotá\n"
        "- Guarda las ventas por vendedor en un archivo CSV"
    )
    st.caption(f"Los CSV quedan en `{EXPORT_DIR}`.")

for index, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("rows") is not None:
            rows = message["rows"]
            if rows:
                st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
                analysis = message.get("analysis")
                if analysis and analysis.wants_chart:
                    _chart(rows, analysis)
                if message.get("csv_path"):
                    csv_path = Path(message["csv_path"])
                    if csv_path.exists():
                        st.download_button(
                            "⬇️ Descargar CSV",
                            data=csv_path.read_bytes(),
                            file_name=csv_path.name,
                            mime="text/csv",
                            key=f"download-{index}",
                        )
                elif message.get("csv_bytes"):
                    st.download_button(
                        "⬇️ Descargar CSV",
                        data=message["csv_bytes"],
                        file_name=message["csv_name"],
                        mime="text/csv",
                        key=f"download-{index}",
                    )
            if message.get("sql"):
                with st.expander("Ver consulta SQL generada"):
                    st.code(message["sql"], language="sql")

if prompt := st.chat_input("¿Qué quieres saber sobre las ventas?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Interpretando la solicitud y consultando la base de datos…"):
            try:
                history = [
                    {"role": item["role"], "content": item["content"]}
                    for item in st.session_state.messages[:-1]
                ]
                result = _run(ask_sales_agent(prompt, history))
                analysis = result["analysis"]
                rows = result.get("rows", [])
                answer = result.get("answer", "")
                csv_path = save_csv(rows, analysis.filename) if analysis.wants_csv and rows else None
                st.markdown(answer)
                if rows:
                    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
                    if analysis.wants_chart:
                        _chart(rows, analysis)
                    if csv_path:
                        st.success(f"CSV guardado en `{csv_path}`.")
                        st.download_button(
                            "⬇️ Descargar CSV",
                            data=csv_path.read_bytes(),
                            file_name=csv_path.name,
                            mime="text/csv",
                            key=f"download-current-{len(st.session_state.messages)}",
                        )
                with st.expander("Ver consulta SQL generada"):
                    st.code(analysis.sql, language="sql")
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "rows": rows,
                        "analysis": analysis,
                        "sql": analysis.sql,
                        "csv_path": str(csv_path) if csv_path else None,
                    }
                )
            except Exception as exc:
                answer = (
                    f"No pude completar la consulta: {exc}\n\n"
                    "Verifica que PostgreSQL esté activo y que MCP, la API key y las "
                    "variables de conexión estén configuradas."
                )
                st.error(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
