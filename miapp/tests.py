from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from .models import Dato, Producto


class CrudTests(TestCase):
    def setUp(self):
        # Creo datos separados para comprobar el CRUD sin tocar la base de trabajo.
        self.user = User.objects.create_superuser("prueba", password="ClavePrueba!2026")
        self.dato = Dato.objects.create(nombre="Cuadernos", valor=24)
        self.client.force_login(self.user)

    def test_modelos_se_representan_por_nombre(self):
        self.assertEqual(str(self.dato), "Cuadernos")
        producto = Producto(nombre="Lápiz", precio="490.00")
        self.assertEqual(str(producto), "Lápiz")

    def test_vistas_exigen_sesion(self):
        self.client.logout()
        for name, args in [("panel", []), ("lista", []), ("crear", []), ("editar", [self.dato.id]), ("eliminar", [self.dato.id])]:
            url = reverse(name, args=args)
            for method in (self.client.get, self.client.post):
                self.assertRedirects(method(url), f"/login/?next={url}", fetch_redirect_response=False)
        self.assertTrue(Dato.objects.filter(pk=self.dato.pk).exists())

    def test_lista_y_contador_de_sesion(self):
        response = self.client.get(reverse("lista"))
        self.assertContains(response, "Cuadernos")
        self.assertContains(response, "diseño y desarrollo por rcktDev, todos los derechos reservados.")
        self.assertEqual(response.context["total"], 1)
        self.assertNotContains(response, "Valores por registro")
        response = self.client.get(reverse("panel"))
        self.assertContains(response, "Valores por registro")
        self.assertNotContains(response, 'id="buscar"')
        self.assertEqual(self.client.session["visitas"], 1)
        self.client.get(reverse("panel"))
        self.assertEqual(self.client.session["visitas"], 2)

    def test_crear_editar_y_eliminar(self):
        response = self.client.post(reverse("crear"), {"nombre": "Lápices", "valor": -10, "activo": "on"})
        self.assertRedirects(response, reverse("lista"))
        dato = Dato.objects.get(nombre="Lápices")
        self.assertEqual(dato.valor, -10)
        response = self.client.post(reverse("editar", args=[dato.id]), {"nombre": "Lápices nuevos", "valor": 0})
        self.assertRedirects(response, reverse("lista"))
        dato.refresh_from_db()
        self.assertEqual(dato.valor, 0)
        self.assertFalse(dato.activo)
        response = self.client.get(reverse("eliminar", args=[dato.id]))
        self.assertContains(response, "¿Eliminar registro?")
        self.assertTrue(Dato.objects.filter(pk=dato.id).exists())
        self.assertRedirects(self.client.post(reverse("eliminar", args=[dato.id])), reverse("lista"))
        self.assertFalse(Dato.objects.filter(pk=dato.id).exists())

    def test_rechazo_datos_invalidos(self):
        for data in ({}, {"nombre": "", "valor": 2}, {"nombre": "A" * 101, "valor": 2}, {"nombre": "Prueba", "valor": "texto"}, {"nombre": "Prueba", "valor": "1.5"}, {"nombre": "Prueba", "valor": "99999999999999999999"}):
            response = self.client.post(reverse("crear"), data)
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.context["form"].errors)
        self.assertEqual(Dato.objects.count(), 1)

    def test_edicion_invalida_conserva_datos(self):
        response = self.client.post(reverse("editar", args=[self.dato.id]), {"nombre": "Otro", "valor": "abc"})
        self.assertContains(response, 'value="Otro"')
        self.dato.refresh_from_db()
        self.assertEqual(self.dato.nombre, "Cuadernos")

    def test_registro_inexistente_devuelve_404(self):
        for name in ("editar", "eliminar"):
            self.assertEqual(self.client.get(reverse(name, args=[99999])).status_code, 404)

    def test_post_sin_csrf_no_cambia_datos(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post(reverse("eliminar", args=[self.dato.id])).status_code, 403)
        self.assertEqual(client.post(reverse("crear"), {"nombre": "No", "valor": 1}).status_code, 403)
        self.assertEqual(Dato.objects.count(), 1)

    def test_nombre_html_se_muestra_como_texto(self):
        self.dato.nombre = '<script>alert("x")</script>'
        self.dato.save()
        response = self.client.get(reverse("lista"))
        self.assertNotContains(response, '<script>alert("x")</script>')
        self.assertContains(response, '&lt;script&gt;')

    def test_paginas_y_lista_vacia(self):
        for name, args in [("crear", []), ("editar", [self.dato.id]), ("eliminar", [self.dato.id]), ("registro", [])]:
            self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 200)
        Dato.objects.all().delete()
        self.assertContains(self.client.get(reverse("lista")), "Tu primer registro empieza aquí.")

    def test_login_logout_y_registro(self):
        self.client.logout()
        self.assertContains(self.client.get(reverse("login")), "Iniciar sesión")
        self.assertRedirects(self.client.post(reverse("login"), {"username": "prueba", "password": "ClavePrueba!2026"}), reverse("panel"))
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))
        self.assertRedirects(self.client.post(reverse("registro"), {"username": "nuevo", "password1": "OtraClave!2026", "password2": "OtraClave!2026"}), reverse("panel"))
        self.assertTrue(User.objects.get(username="nuevo").check_password("OtraClave!2026"))

    def test_dos_modelos_en_administrador(self):
        self.user.is_staff = True
        self.user.is_superuser = True
        self.user.save()
        for name in ("admin:miapp_dato_changelist", "admin:miapp_producto_changelist"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)


class PermissionTests(TestCase):
    def setUp(self):
        self.reader = User.objects.create_user("consulta", password="ClavePrueba!2026")
        self.dato = Dato.objects.create(nombre="Original", valor=12)
        self.client.force_login(self.reader)

    def test_consulta_no_puede_modificar_por_url(self):
        for name, args in [("crear", []), ("editar", [self.dato.pk]), ("eliminar", [self.dato.pk])]:
            for method in (self.client.get, self.client.post):
                response = method(reverse(name, args=args), {"nombre": "Cambio", "valor": 99})
                self.assertEqual(response.status_code, 403)
        self.dato.refresh_from_db()
        self.assertEqual((self.dato.nombre, self.dato.valor, Dato.objects.count()), ("Original", 12, 1))

    def test_consulta_ve_datos_sin_acciones(self):
        for name in ("panel", "lista"):
            response = self.client.get(reverse(name))
            self.assertContains(response, "Original")
            for path in (reverse("crear"), reverse("editar", args=[self.dato.pk]), reverse("eliminar", args=[self.dato.pk])):
                self.assertNotContains(response, f'href="{path}"')
        self.assertContains(self.client.get(reverse("lista")), "Solo consulta")

    def test_staff_necesita_permiso_y_usuario_comun_no_lo_puede_aprovechar(self):
        from django.contrib.auth.models import Permission
        self.reader.is_staff = True
        self.reader.save()
        self.assertEqual(self.client.get(reverse("crear")).status_code, 403)
        self.reader.user_permissions.add(Permission.objects.get(codename="add_dato"))
        self.assertEqual(self.client.get(reverse("crear")).status_code, 200)
        self.assertEqual(self.client.post(reverse("eliminar", args=[self.dato.pk])).status_code, 403)
        self.reader.is_staff = False
        self.reader.save()
        self.assertEqual(self.client.post(reverse("crear"), {"nombre": "No", "valor": 3}).status_code, 403)

    def test_al_registrarse_no_se_obtienen_privilegios(self):
        self.client.logout()
        self.client.post(reverse("registro"), {"username": "nuevo", "password1": "OtraClave!2026", "password2": "OtraClave!2026", "is_staff": "on", "is_superuser": "on"})
        user = User.objects.get(username="nuevo")
        self.assertFalse(user.is_staff or user.is_superuser)
        self.assertEqual(self.client.post(reverse("crear"), {"nombre": "No", "valor": 3}).status_code, 403)

    def test_login_no_redirige_a_sitio_externo(self):
        self.client.logout()
        response = self.client.post(reverse("login") + "?next=https://example.org", {"username": "consulta", "password": "ClavePrueba!2026"})
        self.assertRedirects(response, reverse("panel"))

    def test_cabeceras_y_cookie_de_sesion(self):
        response = self.client.get(reverse("panel"))
        self.assertEqual(response.headers["X-Frame-Options"], "DENY")
        self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
        self.assertTrue(response.cookies["sessionid"]["httponly"])
        self.assertEqual(response.cookies["sessionid"]["samesite"], "Lax")
