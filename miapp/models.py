from django.db import models
from django.utils import timezone


class Dato(models.Model):
    # Guardo el nombre y el valor del registro. La fecha y el estado completan sus datos.
    nombre = models.CharField(max_length=100)
    valor = models.IntegerField()
    fecha_creacion = models.DateTimeField(default=timezone.now, editable=False)
    activo = models.BooleanField(default=True)

    def __str__(self):
        # Muestro el nombre del registro cuando Django necesita representarlo como texto.
        return self.nombre


class Producto(models.Model):
    # Administro esta segunda tabla desde el administrador de Django.
    nombre = models.CharField(max_length=100)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    disponible = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Perfil(models.Model):
    usuario = models.OneToOneField("auth.User", on_delete=models.CASCADE, related_name="perfil")
    cargo = models.CharField("Cargo o descripción", max_length=80, blank=True)
    # Guardo solo una miniatura JPEG validada, nunca el archivo original.
    foto = models.BinaryField(blank=True, default=bytes)
    ultima_notificacion = models.PositiveBigIntegerField(default=0)


class Notificacion(models.Model):
    autor = models.ForeignKey("auth.User", null=True, on_delete=models.SET_NULL)
    texto = models.CharField(max_length=255)
    fecha = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-id"]
