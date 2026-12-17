from django.contrib.auth import views as auth_views
from django.urls import include, path
from rest_framework.routers import DefaultRouter


from . import views

router = DefaultRouter()
router.register("datos", views.DatoViewSet)

urlpatterns = [
    path("perfil/", views.perfil, name="perfil"),
    path("perfil/foto/", views.foto_perfil, name="foto_perfil"),
    path("notificaciones/leidas/", views.leer_notificaciones, name="leer_notificaciones"),
    path("api/hora/", views.hora_actual, name="hora_actual"),
    path("api/", include(router.urls)),
    path("", views.panel, name="panel"),
    path("registros/", views.lista, name="lista"),
    path("crear/", views.crear, name="crear"),
    path("editar/<int:id>/", views.editar, name="editar"),
    path("eliminar/<int:id>/", views.eliminar, name="eliminar"),
    path("login/", auth_views.LoginView.as_view(template_name="miapp/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("registro/", views.registro, name="registro"),

]
