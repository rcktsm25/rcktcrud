import json
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from miapp.models import Dato, Producto


class Command(BaseCommand):
    help = "Agrega ejemplos y una cuenta de revisión sin reemplazar registros existentes."

    def handle(self, *args, **options):
        if settings.PRODUCTION:
            raise CommandError("Los datos y la cuenta de demostración solo se preparan en desarrollo.")
        # Busco por nombre para no pisar los IDs que ya existen en TiDB.
        ejemplos = json.loads((Path(settings.BASE_DIR) / "datos.json").read_text())
        for ejemplo in ejemplos:
            modelo = Dato if ejemplo["model"] == "miapp.dato" else Producto
            campos = dict(ejemplo["fields"])
            nombre = campos.pop("nombre")
            modelo.objects.get_or_create(nombre=nombre, defaults=campos)
        User = get_user_model()
        if not User.objects.filter(username="rckt_demo").exists():
            User.objects.create_user(username="rckt_demo", password="RcktDemo!2026")
            self.stdout.write("Cuenta rckt_demo creada, sin permisos de administrador.")
        else:
            self.stdout.write("La cuenta rckt_demo ya existe; no cambio su contraseña.")
        self.stdout.write(self.style.SUCCESS("Datos de ejemplo preparados."))
