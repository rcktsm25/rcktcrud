"""Configuración para ejecutar la entrega local sin conexión a TiDB."""
import os
from pathlib import Path

# La selección ocurre antes de cargar settings, para no importar MySQL.
os.environ.setdefault("RCKT_SQLITE_PATH", str(Path(__file__).resolve().parent.parent / "db.sqlite3"))

from .settings import *  # noqa: F401,F403,E402
