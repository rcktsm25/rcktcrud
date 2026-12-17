from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.db.models import Value
from django.db.models.functions import Greatest
from django.http import Http404, HttpResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from rest_framework import viewsets

from .forms import DatoForm, PerfilForm
from .models import Dato, Notificacion, Perfil
from .notifications import registrar_movimiento
from .permissions import admin_permission_required
from .serializers import DatoSerializer


class DatoViewSet(viewsets.ModelViewSet):
    queryset = Dato.objects.all().order_by("id")
    serializer_class = DatoSerializer


@login_required
def panel(request):
    # Mantengo el resumen en su propia página y cuento solo las visitas al panel.
    datos = Dato.objects.all().order_by("id")
    visitas = request.session.get("visitas", 0) + 1
    request.session["visitas"] = visitas
    return render(request, "miapp/panel.html", {
        "datos": datos, "total": datos.count(), "visitas": visitas,
    })


def lista(request):
    # Dejo la tabla y sus acciones en /registros/, separadas del resumen.
    datos = Dato.objects.all().order_by("id")
    return render(request, "miapp/lista.html", {"datos": datos, "total": datos.count()})


@login_required
@admin_permission_required("miapp.add_dato")
@require_http_methods(["GET", "POST"])
@transaction.atomic
def crear(request):
    # En GET muestro el formulario. En POST lo valido antes de crear el registro.
    form = DatoForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        dato = form.save()
        registrar_movimiento(request.user, "Creó", dato)
        messages.success(request, "Registro creado.")
        return redirect("lista")
    return render(request, "miapp/crear.html", {"form": form})


@login_required
@admin_permission_required("miapp.change_dato")
@require_http_methods(["GET", "POST"])
@transaction.atomic
def editar(request, id):
    # Si el registro ya no existe, respondo con 404 en vez de un error del servidor.
    dato = get_object_or_404(Dato, id=id)
    form = DatoForm(request.POST if request.method == "POST" else None, instance=dato)
    if request.method == "POST" and form.is_valid():
        dato = form.save()
        registrar_movimiento(request.user, "Actualizó", dato)
        messages.success(request, "Cambios guardados.")
        return redirect("lista")
    return render(request, "miapp/editar.html", {"dato": dato, "form": form})


@login_required
@admin_permission_required("miapp.delete_dato")
@require_http_methods(["GET", "POST"])
@transaction.atomic
def eliminar(request, id):
    dato = get_object_or_404(Dato, id=id)
    # Solo borro en POST, después de confirmar. Abrir el enlace no elimina nada.
    if request.method == "POST":
        registrar_movimiento(request.user, "Eliminó", dato)
        dato.delete()
        messages.success(request, "Registro eliminado.")
        return redirect("lista")
    return render(request, "miapp/eliminar.html", {"dato": dato})


def registro(request):
    # Uso el formulario de Django para validar la cuenta y guardar un hash de la contraseña.
    form = UserCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        usuario = form.save()
        login(request, usuario)
        return redirect("panel")
    return render(request, "miapp/registro.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def perfil(request):
    actual = Perfil.objects.filter(usuario=request.user).first()
    form = PerfilForm(request.POST if request.method == "POST" else None,
                      request.FILES if request.method == "POST" else None,
                      instance=request.user, initial={"cargo": actual.cargo if actual else ""})
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            usuario = form.save(commit=False)
            usuario.save(update_fields=["first_name", "last_name", "email"])
            actual, _ = Perfil.objects.get_or_create(usuario=request.user)
            actual.cargo = form.cleaned_data["cargo"]
            fields = ["cargo"]
            if form.cleaned_data["quitar_foto"] or form.cleaned_data["foto"] is not None:
                actual.foto = form.cleaned_data["foto"] or b""
                fields.append("foto")
            actual.save(update_fields=fields)
        messages.success(request, "Perfil actualizado.")
        return redirect("perfil")
    return render(request, "miapp/perfil.html", {"form": form})


@login_required
@require_http_methods(["GET"])
def foto_perfil(request):
    actual = Perfil.objects.filter(usuario=request.user).first()
    if not actual or not actual.foto:
        raise Http404
    response = HttpResponse(bytes(actual.foto), content_type="image/jpeg")
    response["Cache-Control"] = "private, no-store"
    response["Content-Disposition"] = 'inline; filename="perfil.jpg"'
    return response


@login_required
@require_http_methods(["POST"])
def leer_notificaciones(request):
    try:
        limite = int(request.POST.get("hasta", ""))
    except (TypeError, ValueError):
        return HttpResponseBadRequest("Notificación inválida.")
    if not 0 < limite <= 9223372036854775807 or not Notificacion.objects.filter(pk=limite).exists():
        return HttpResponseBadRequest("Notificación inválida.")
    actual, _ = Perfil.objects.get_or_create(usuario=request.user)
    # Solo marco los avisos que se mostraron; los que lleguen después siguen pendientes.
    Perfil.objects.filter(pk=actual.pk).update(ultima_notificacion=Greatest("ultima_notificacion", Value(limite)))
    return redirect("admin:index" if request.POST.get("origen") == "admin" and request.user.is_staff else "panel")


@login_required
@require_http_methods(["GET"])
def hora_actual(request):
    """Devuelve la hora actual del servidor en formato HH:MM:SS y timestamp en ms."""
    ahora = timezone.localtime()
    response = JsonResponse({
        "hora": ahora.strftime("%H:%M:%S"),
        "timestamp": int(ahora.timestamp() * 1000),
    })
    response["Cache-Control"] = "no-store"
    return response
