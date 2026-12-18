from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from io import StringIO
from rest_framework.test import APIClient

from .models import Dato


class DatosInicialesTests(TestCase):
    @override_settings(PRODUCTION=False)
    def test_preparar_datos_no_crea_usuarios_y_es_repetible(self):
        call_command("preparar_datos", stdout=StringIO())
        cantidad = Dato.objects.count()
        self.assertGreater(cantidad, 0)
        call_command("preparar_datos", stdout=StringIO())
        self.assertEqual(Dato.objects.count(), cantidad)
        self.assertFalse(get_user_model().objects.exists())


class DatoAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user(
            username="alumno", password="PruebaClase7!2026"
        )
        cls.dato = Dato.objects.create(nombre="Dato 1", valor=10)

    def setUp(self):
        self.client = APIClient()
        self.detalle = f"/api/datos/{self.dato.pk}/"

    def test_lectura_publica_html_y_json(self):
        self.assertContains(self.client.get("/"), "Dato 1")
        response = self.client.get("/api/datos/?format=json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [
            {"id": self.dato.pk, "nombre": "Dato 1", "valor": 10, "activo": True}
        ])
        self.assertEqual(self.client.get(self.detalle).status_code, 200)
        self.assertEqual(self.client.get("/api/datos/999999/").status_code, 404)
        self.assertContains(self.client.get("/api/datos/"), "Dato 1")

    def test_escritura_anonima_prohibida(self):
        for method, url in (("post", "/api/datos/"), ("put", self.detalle),
                            ("patch", self.detalle), ("delete", self.detalle)):
            with self.subTest(method=method):
                response = getattr(self.client, method)(
                    url, {"nombre": "Cambio", "valor": 30}, format="json"
                )
                self.assertEqual(response.status_code, 403)
        self.dato.refresh_from_db()
        self.assertEqual(self.dato.valor, 10)
        self.assertEqual(Dato.objects.count(), 1)

    def test_crud_con_sesion_y_validacion(self):
        self.assertTrue(self.client.login(username="alumno", password="PruebaClase7!2026"))
        response = self.client.post("/api/datos/", {"nombre": "Dato 3", "valor": 30, "activo": False}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertFalse(response.json()["activo"])
        url = f"/api/datos/{response.json()['id']}/"
        self.assertContains(self.client.get("/"), "Dato 3")
        self.assertEqual(self.client.post("/api/datos/", {"valor": 30}, format="json").status_code, 400)
        response = self.client.put(url, {"nombre": "Dato 3", "valor": 35}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["valor"], 35)
        response = self.client.patch(url, {"activo": True}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["activo"])
        self.assertTrue(Dato.objects.get(pk=response.json()["id"]).activo)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_sesion_exige_csrf_para_escribir(self):
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(self.usuario)
        data = {"nombre": "Dato CSRF", "valor": 40}
        self.assertEqual(client.post("/api/datos/", data, format="json").status_code, 403)
        client.get("/")
        response = client.post("/api/datos/", data, format="json",
                               HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value)
        self.assertEqual(response.status_code, 201)

    def test_login_y_logout_retiran_acceso_de_escritura(self):
        response = self.client.post("/login/", {"username": "alumno", "password": "PruebaClase7!2026"})
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get("/api/datos/", HTTP_ACCEPT="text/html"), "Crear registro · POST")
        self.assertEqual(self.client.post("/logout/").status_code, 302)
        self.assertNotContains(self.client.get("/api/datos/", HTTP_ACCEPT="text/html"), "Crear registro · POST")
        self.assertEqual(self.client.post("/api/datos/", {"nombre": "Bloqueado", "valor": 1}, format="json").status_code, 403)
