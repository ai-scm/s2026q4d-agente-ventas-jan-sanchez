"""Persistencia local de resultados del agente."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPORT_DIR = PROJECT_ROOT / "exports"


def save_csv(rows: list[dict[str, Any]], filename: str) -> Path:
    """Guarda filas de consulta como CSV UTF-8 en la carpeta exports del proyecto."""
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = Path(filename).name
    safe_name = re.sub(r"[^A-Za-z0-9_.-]", "_", safe_name).strip("._")
    if not safe_name:
        safe_name = "resultado_ventas.csv"
    if not safe_name.lower().endswith(".csv"):
        safe_name += ".csv"
    destination = EXPORT_DIR / safe_name
    pd.DataFrame(rows).to_csv(destination, index=False, encoding="utf-8-sig")
    return destination
