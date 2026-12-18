"""Crea el ZIP de Vercel solo con el código y los recursos de la web."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / "output" / "entregas" / "RCKTCRUD_vercel.zip"


def empaquetar():
    ZIP.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(ZIP, "w", ZIP_DEFLATED) as archivo:
        for ruta in ("manage.py", "config/__init__.py", "config/urls.py",
                     "config/wsgi.py", "config/asgi.py"):
            archivo.write(ROOT / ruta, ruta)
        # Este paquete siempre usa producción, incluso si faltan variables del sistema.
        archivo.write(ROOT / "config/settings.py", "config/base.py")
        archivo.writestr("config/settings.py", 'import os\nos.environ["VERCEL"] = "1"\nfrom .base import *\n')
        for carpeta in ("miapp", "templates"):
            for ruta in sorted((ROOT / carpeta).rglob("*")):
                if ruta.name == "tests.py" or ruta.is_symlink() or not ruta.is_file():
                    continue
                if ruta.suffix in {".py", ".html", ".css", ".js", ".svg", ".ttf", ".woff2", ".txt"}:
                    archivo.write(ruta, ruta.relative_to(ROOT))
        deps = (ROOT / "requirements-vercel.txt").read_text()
        archivo.writestr("requirements.txt", deps.replace(
            "-r requirements.txt", (ROOT / "requirements.txt").read_text().strip()))
        archivo.writestr(".python-version", "3.13\n")
    print(ZIP)


if __name__ == "__main__":
    empaquetar()
