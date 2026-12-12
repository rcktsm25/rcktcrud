from .models import Notificacion


def registrar_movimiento(usuario, accion, objeto):
    # Comparto los cambios del CRUD y del administrador en la misma campana.
    tipo = "producto" if objeto._meta.model_name == "producto" else "registro"
    Notificacion.objects.create(autor=usuario, texto=f'{accion} el {tipo} «{objeto.nombre}».')
