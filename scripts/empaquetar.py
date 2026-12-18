"""Genera la entrega SQLite con ejemplos y sin copiar credenciales o cuentas reales.

Ejecutar con el entorno del proyecto: python scripts/empaquetar.py
"""
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED


ROOT = Path(__file__).resolve().parent.parent
DESTINO = ROOT / "output" / "entregas" / "RCKTCRUD_clase8.zip"


def empaquetar():
    with tempfile.TemporaryDirectory(prefix="rckt-entrega-") as temporal:
        proyecto = Path(temporal) / "RCKTCRUD"
        proyecto.mkdir()
        # Copio solo código, plantillas y recursos públicos. Nunca la base original.
        archivos = [ROOT / nombre for nombre in (
            "manage.py", "README.md", "requirements.txt", "requirements-portable.txt",
            "datos.json", ".gitignore", "config/conexion.ejemplo.json",
        )]
        for carpeta, extensiones in (
            ("config", {".py"}),
            ("miapp", {".py", ".html", ".css", ".js", ".svg", ".woff2", ".ttf", ".txt"}),
            ("templates", {".html"}),
            ("scripts", {".py"}),
            ("docs", {".md"}),
            ("capturas", {".png"}),
        ):
            archivos.extend(p for p in (ROOT / carpeta).rglob("*")
                            if p.is_file() and p.suffix in extensiones
                            and "__pycache__" not in p.parts)
        for origen in archivos:
            destino = proyecto / origen.relative_to(ROOT)
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(origen, destino)

        entorno = {k: v for k, v in os.environ.items()
                   if not k.startswith(("DJANGO_", "TIDB_", "RCKT_SQLITE_"))}
        entorno.update(DJANGO_ENV="development", DJANGO_SECRET_KEY=secrets.token_urlsafe(64))
        for comando in ("migrate", "preparar_datos", "check"):
            subprocess.run([sys.executable, "manage.py", comando,
                            "--settings=config.settings_portable"],
                           cwd=proyecto, env=entorno, check=True)

        DESTINO.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(DESTINO, "w", ZIP_DEFLATED) as archivo:
            for ruta in sorted(proyecto.rglob("*")):
                if ruta.is_file() and "__pycache__" not in ruta.parts:
                    archivo.write(ruta, ruta.relative_to(Path(temporal)))
        print(f"Entrega creada: {DESTINO}")


if __name__ == "__main__":
    empaquetar()
