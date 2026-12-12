from django.contrib import admin

from .models import Dato, Producto
from .notifications import registrar_movimiento
from django.db import transaction


class AvisosAdmin(admin.ModelAdmin):
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        registrar_movimiento(request.user, "Actualizó" if change else "Creó", obj)

    def delete_model(self, request, obj):
        registrar_movimiento(request.user, "Eliminó", obj)
        super().delete_model(request, obj)

    def delete_queryset(self, request, queryset):
        with transaction.atomic():
            for obj in queryset:
                registrar_movimiento(request.user, "Eliminó", obj)
            super().delete_queryset(request, queryset)


# Registro las dos tablas para poder mantenerlas desde /admin/.
@admin.register(Dato)
class DatoAdmin(AvisosAdmin):
    list_display = ("id", "nombre", "valor", "activo", "fecha_creacion")
    search_fields = ("nombre",)
    list_filter = ("activo",)


@admin.register(Producto)
class ProductoAdmin(AvisosAdmin):
    list_display = ("nombre", "precio", "stock", "disponible")
    search_fields = ("nombre",)
    list_filter = ("disponible",)


admin.site.site_header = "RCKTCRUD · Administración"
admin.site.site_title = "RCKTCRUD"
admin.site.index_title = "Mis tablas"
