from .models import Notificacion, Perfil


def account_header(request):
    if not request.user.is_authenticated:
        return {}
    perfil = Perfil.objects.filter(usuario=request.user).first()
    avisos = Notificacion.objects.select_related("autor").all()
    ultimos = list(avisos[:8])
    leida = perfil.ultima_notificacion if perfil else 0
    return {
        "perfil_actual": perfil,
        "nombre_perfil": request.user.get_full_name() or request.user.username,
        "notificaciones": ultimos,
        "avisos_pendientes": avisos.filter(id__gt=leida).count(),
        "ultimo_aviso": ultimos[0].id if ultimos else 0,
        "ultimo_aviso_leido": leida,
    }
