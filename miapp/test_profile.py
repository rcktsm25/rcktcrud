from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse
from PIL import Image

from .models import Dato, Notificacion, Perfil, Producto


class ProfileTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("consulta", password="Consulta!2026")
        self.other = User.objects.create_user("otra", password="Consulta!2026")
        self.client.force_login(self.user)

    def photo(self, size=(40, 40)):
        buffer = BytesIO()
        Image.new("RGB", size, "green").save(buffer, "PNG")
        return SimpleUploadedFile("foto.png", buffer.getvalue(), content_type="image/png")

    def test_actualiza_solo_mi_perfil_y_codifica_foto(self):
        response = self.client.post(reverse("perfil"), {
            "first_name": "Samuel", "last_name": "Prueba", "email": "sam@example.com",
            "cargo": "Desarrollador", "foto": self.photo(), "is_staff": "on",
            "is_superuser": "on", "usuario": self.other.pk,
        })
        self.assertRedirects(response, reverse("perfil"))
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_staff or self.user.is_superuser)
        self.assertEqual(self.user.first_name, "Samuel")
        self.assertFalse(Perfil.objects.filter(usuario=self.other).exists())
        response = self.client.get(reverse("foto_perfil"))
        self.assertEqual(response["Content-Type"], "image/jpeg")
        self.assertEqual(response["Cache-Control"], "private, no-store")
        with Image.open(BytesIO(response.content)) as photo:
            self.assertEqual(photo.size, (256, 256))
            self.assertEqual(photo.format, "JPEG")
        self.assertContains(self.client.get(reverse("panel")), "Desarrollador")

    def test_archivos_invalidos_no_se_guardan(self):
        invalid = [
            SimpleUploadedFile("foto.jpg", b'<svg onload="alert(1)"></svg>', content_type="image/jpeg"),
            SimpleUploadedFile("foto.png", b"x" * (2 * 1024 * 1024 + 1)),
            self.photo((4097, 1)),
        ]
        for photo in invalid:
            response = self.client.post(reverse("perfil"), {"first_name": "No guardar", "foto": photo})
            self.assertEqual(response.status_code, 200)
            self.assertIn("foto", response.context["form"].errors)
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "")
        self.assertFalse(Perfil.objects.filter(usuario=self.user).exists())

    def test_no_expongo_fotos_de_otras_cuentas(self):
        Perfil.objects.create(usuario=self.other, foto=b"otro")
        self.assertEqual(self.client.get(reverse("foto_perfil"), {"usuario": self.other.pk}).status_code, 404)
        self.client.logout()
        for route in ("perfil", "foto_perfil", "leer_notificaciones"):
            self.assertEqual(self.client.get(reverse(route)).status_code, 302)

    def test_quitar_foto_y_validar_correo(self):
        Perfil.objects.create(usuario=self.user, foto=b"anterior")
        response = self.client.post(reverse("perfil"), {"email": "incorrecto", "quitar_foto": "on"})
        self.assertIn("email", response.context["form"].errors)
        self.assertTrue(Perfil.objects.get(usuario=self.user).foto)
        self.client.post(reverse("perfil"), {"quitar_foto": "on"})
        self.assertFalse(Perfil.objects.get(usuario=self.user).foto)

    def test_perfil_y_lectura_exigen_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        for route in ("perfil", "leer_notificaciones"):
            self.assertEqual(client.post(reverse(route), {}).status_code, 403)


class NotificationTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("admin", password="Admin!2026")
        self.reader = User.objects.create_user("consulta", password="Consulta!2026")
        self.client.force_login(self.admin)

    def test_crud_emite_avisos_reales(self):
        self.client.post(reverse("crear"), {"nombre": "Prueba", "valor": 3})
        dato = Dato.objects.get()
        self.client.post(reverse("editar", args=[dato.pk]), {"nombre": "Nuevo", "valor": 4})
        self.client.post(reverse("eliminar", args=[dato.pk]))
        self.assertEqual(Notificacion.objects.count(), 3)
        self.assertEqual(Notificacion.objects.first().autor, self.admin)
        self.assertIn("Eliminó", Notificacion.objects.first().texto)

    def test_no_emite_aviso_si_falla_o_no_tiene_permiso(self):
        self.client.post(reverse("crear"), {"nombre": "Prueba", "valor": "invalido"})
        self.client.force_login(self.reader)
        self.client.post(reverse("crear"), {"nombre": "Prueba", "valor": 1})
        self.assertFalse(Notificacion.objects.exists())

    def test_lectura_independiente_y_avisos_nuevos(self):
        old = Notificacion.objects.create(autor=self.admin, texto="Creó un registro.")
        new = Notificacion.objects.create(autor=self.admin, texto="Actualizó un registro.")
        self.client.force_login(self.reader)
        self.assertEqual(self.client.get(reverse("leer_notificaciones")).status_code, 405)
        self.client.post(reverse("leer_notificaciones"), {"hasta": old.pk})
        self.assertEqual(self.client.get(reverse("panel")).context["avisos_pendientes"], 1)
        self.assertFalse(Perfil.objects.filter(usuario=self.admin).exists())
        self.client.post(reverse("leer_notificaciones"), {"hasta": new.pk})
        self.client.post(reverse("leer_notificaciones"), {"hasta": old.pk})
        self.assertEqual(Perfil.objects.get(usuario=self.reader).ultima_notificacion, new.pk)
        for value in ("abc", "-1", "9" * 100):
            self.assertEqual(self.client.post(reverse("leer_notificaciones"), {"hasta": value}).status_code, 400)

    def test_notificacion_escapa_html_y_admite_autor_eliminado(self):
        Notificacion.objects.create(autor=self.admin, texto='<script>alert("x")</script>')
        Notificacion.objects.create(texto="Registro eliminado.")
        response = self.client.get(reverse("panel"))
        self.assertContains(response, "&lt;script&gt;")
        self.assertNotContains(response, '<script>alert("x")</script>')
        self.assertContains(response, "Administrador")

    def test_admin_crear_y_eliminar_en_lote_emiten_avisos(self):
        self.client.post(reverse("admin:miapp_producto_add"), {"nombre": "Producto", "precio": "100", "stock": "1", "disponible": "on", "_save": "Guardar"})
        producto = Producto.objects.get()
        self.assertEqual(Notificacion.objects.count(), 1)
        self.client.post(reverse("admin:miapp_producto_changelist"), {"action": "delete_selected", "_selected_action": [producto.pk], "post": "yes"})
        self.assertFalse(Producto.objects.exists())
        self.assertEqual(Notificacion.objects.count(), 2)
