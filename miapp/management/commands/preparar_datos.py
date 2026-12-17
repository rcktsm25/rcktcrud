import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from miapp.models import Dato, Producto


class Command(BaseCommand):
    help = "Agrega datos de ejemplo sin reemplazar registros existentes ni crear usuarios."

    def handle(self, *args, **options):
        if settings.PRODUCTION:
            raise CommandError("Los datos de ejemplo solo se preparan en desarrollo.")
        # Busco por nombre para no pisar los IDs que ya existen en TiDB.
        ejemplos = json.loads((Path(settings.BASE_DIR) / "datos.json").read_text())
        for ejemplo in ejemplos:
            modelo = Dato if ejemplo["model"] == "miapp.dato" else Producto
            campos = dict(ejemplo["fields"])
            nombre = campos.pop("nombre")
            modelo.objects.get_or_create(nombre=nombre, defaults=campos)
        self.stdout.write(self.style.SUCCESS("Datos de ejemplo preparados."))
