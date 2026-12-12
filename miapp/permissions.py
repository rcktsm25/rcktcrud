from functools import wraps

from django.core.exceptions import PermissionDenied


def can_manage(user, action):
    # Exijo acceso de administrador y el permiso de la acción, igual que en Django Admin.
    return user.is_active and user.is_staff and user.has_perm(f"miapp.{action}_dato")


def admin_permission_required(permission):
    def decorator(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if not (request.user.is_active and request.user.is_staff and request.user.has_perm(permission)):
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return wrapped
    return decorator


def crud_permissions(request):
    return {f"can_{action}_dato": can_manage(request.user, action)
            for action in ("add", "change", "delete")}
