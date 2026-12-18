# RCKTCRUD — Evaluación N.º 3

## 1. La aplicación

Hice RCKTCRUD con Django para gestionar registros. En la página principal puedo ver la tabla sin iniciar sesión. Para trabajar con los mismos datos desde la API usé Django REST Framework.

La tabla principal se llama `Dato`. Cada registro tiene un identificador automático (`id`), un nombre (`nombre`), un número entero (`valor`) y un estado (`activo`) que indica si está activo o inactivo. También guardo la fecha y hora de creación en `fecha_creacion`.

## 2. Cómo ejecutarla

Usé Python 3.13 y SQLite. Desde la carpeta donde está `manage.py`, creo y activo el entorno virtual.

En macOS o Linux uso estos comandos.

```sh
python3 -m venv venv
source venv/bin/activate
```

En Windows uso PowerShell.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Después instalo las dependencias, aplico las migraciones y levanto el servidor.

```sh
pip install -r requirements.txt
python manage.py migrate
python manage.py preparar_datos
python manage.py runserver
```

Abro la [página principal](http://127.0.0.1:8000/) para ver los datos de ejemplo. Para probar los cambios desde la API, [creo mi cuenta](http://127.0.0.1:8000/registro/) e [inicio sesión](http://127.0.0.1:8000/login/). La base SQLite y las cuentas locales quedan fuera del repositorio.

Para desplegar la aplicación con TiDB sigo [los pasos de Vercel](docs/vercel.md).

## 3. La API

En [la API](http://127.0.0.1:8000/api/datos/) puedo consultar los registros sin iniciar sesión. Para crear, editar o eliminar un registro tengo que iniciar sesión.

| Método | Dirección | Qué hace |
| --- | --- | --- |
| GET | `/api/datos/` | Lista todos los registros. |
| GET | `/api/datos/<id>/` | Muestra un registro por su ID. |
| POST | `/api/datos/` | Crea un registro. |
| PUT | `/api/datos/<id>/` | Actualiza el registro completo. |
| PATCH | `/api/datos/<id>/` | Actualiza solo los campos que envío. |
| DELETE | `/api/datos/<id>/` | Elimina el registro. |

Por ejemplo, para consultar el registro con ID 3 uso `/api/datos/3/`. La API devuelve `id`, `nombre`, `valor` y `activo`. La fecha de creación queda guardada en la base de datos.
