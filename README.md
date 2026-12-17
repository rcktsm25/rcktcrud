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
python manage.py preparar_datos
python manage.py createsuperuser
python manage.py runserver
```

Abro http://127.0.0.1:8000/. En Windows activo el entorno con `venv\Scripts\activate`.

La pauta pide mysqlclient con `ssl_mode="REQUIRED"`. En mi Mac falla su biblioteca nativa, por eso dejé PyMySQL como alternativa con verificación TLS.

## 3. Acceso

Creo mi propia cuenta en `/registro/` o inicio sesión en `/login/`. Para administrar desde Django Admin uso el usuario que genero con `createsuperuser`. El comando `preparar_datos` agrega registros de ejemplo sin crear usuarios ni contraseñas compartidas.

## 4. Cómo funciona

Las rutas llaman a las vistas, que consultan los modelos y muestran las plantillas. Uso `ModelForm` para validar, POST con CSRF para guardar o eliminar y confirmación antes de borrar. Después vuelvo a la lista.

El acceso usa `LoginView`, `LogoutView` y `login_required`. El listado `/registros/` es público; el panel exige sesión. Los formularios HTML para modificar registros requieren un administrador con permisos. Guardo las visitas al panel en la sesión. Cada usuario edita su perfil y marca sus notificaciones como leídas; las fotos se validan y se convierten a miniaturas.

La API de la clase 7 está en `/api/datos/` y `/api/datos/<id>/`. Permite consultar sin sesión y crear, editar o eliminar con cualquier usuario autenticado, mediante `IsAuthenticatedOrReadOnly`. Comparte los datos con el listado HTML. Para ver solo JSON uso `/api/datos/?format=json`. Las operaciones con sesión requieren CSRF; el formulario del navegador lo incluye automáticamente.

Para comprobarlo ejecuto:

```sh
python manage.py check
```

Antes de publicar el sitio debo configurar HTTPS, `DJANGO_ENV=production`, una clave privada, dominios permitidos y límites de acceso. Las cuentas administrativas deben usar contraseñas privadas y distintas.

## 5. Evidencias

- [SQL Editor de TiDB con las tablas](capturas/tidb-sql-editor.png).

Diseño y desarrollo: **rcktDev**.
