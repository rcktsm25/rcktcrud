# RCKTCRUD

## 1. Mi proyecto

Hice este CRUD con Django y TiDB Cloud para gestionar registros. Tiene panel, búsqueda, administrador, perfil con foto y notificaciones. Usé Bootstrap 5 y CSS propio para el diseño en blanco, negro y verde lima, con modo claro y oscuro.

Mis modelos principales son `Dato` (nombre, valor, fecha y estado) y `Producto` (nombre, precio, stock y disponibilidad). Incluí seis registros y tres productos de ejemplo.

## 2. Cómo ejecutarlo

Uso Python 3.13. Desde la carpeta del proyecto:

```sh
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp config/conexion.ejemplo.json config/conexion.local.json
```

Creo la base `mi_crud` en TiDB y completo el archivo local con mi conexión. Ese archivo y sus claves no se suben a Git.

```sh
python manage.py migrate
python manage.py preparar_demo
python manage.py createsuperuser
python manage.py runserver
```

Abro http://127.0.0.1:8000/. En Windows activo el entorno con `venv\Scripts\activate`.

La pauta pide mysqlclient con `ssl_mode="REQUIRED"`. En mi Mac falla su biblioteca nativa, por eso dejé PyMySQL como alternativa con verificación TLS. Detallé esa diferencia en [la revisión de la pauta](REVISION_PAUTA.md).

## 3. Cuenta de prueba

`preparar_demo` crea el usuario **rckt_demo**, con contraseña **RcktDemo!2026**. Solo puede consultar. Para crear, editar y eliminar uso el administrador que genero con `createsuperuser`.

## 4. Cómo funciona

Las rutas llaman a las vistas, que consultan los modelos y muestran las plantillas. Uso `ModelForm` para validar, POST con CSRF para guardar o eliminar y confirmación antes de borrar. Después vuelvo a la lista.

El acceso usa `LoginView`, `LogoutView` y `login_required`. Solo los administradores con permisos modifican registros. Guardo las visitas al panel en la sesión. Cada usuario edita su perfil y marca sus notificaciones como leídas; las fotos se validan y se convierten a miniaturas.

Para comprobarlo ejecuto:

```sh
RCKT_SQLITE_PATH=pruebas.sqlite3 python manage.py test miapp
python manage.py check
```

Antes de publicar el sitio debo configurar HTTPS, `DJANGO_ENV=production`, una clave privada, dominios permitidos y límites de acceso. También debo cambiar las claves administrativas y desactivar la cuenta de prueba. Dejé los detalles en [la revisión de seguridad](security_best_practices_report.md).

## 5. Evidencias

- [Panel](capturas/dashboard-desktop.png), [administrador](capturas/admin-claro.png) y [perfil](capturas/perfil-claro.png).
- [SQL Editor de TiDB con las tablas](capturas/tidb-sql-editor.png).
- [Revisión de la pauta](REVISION_PAUTA.md).

Diseño y desarrollo: **rcktDev**.
