# Clase 8 aplicada a RCKTCRUD

La guía permite cambiar el tema. Este proyecto usa registros (`Dato`) en lugar de libros y usa SQLite por defecto. El despliegue en Vercel usa TiDB.

| Paso | Adaptación en el proyecto |
| --- | --- |
| 1. Proyecto | `config`, `miapp`, idioma español de Chile y hora de Santiago. |
| 2. Tabla | `Dato`: nombre, valor y activo; además, fecha de creación. Registrado en Django Admin. |
| 3. Página | `/` muestra la tabla pública y extiende `base.html`. `/panel/` conserva el panel privado. |
| 4. Serializer | `DatoSerializer` entrega id, nombre, valor y activo. |
| 5. API | `DatoViewSet` y `DefaultRouter`, con `/api/datos/` y `/api/datos/<id>/`. |
| 6. CRUD | GET, POST, PUT, PATCH y DELETE comprobados mediante pruebas automatizadas. |
| 7. Sesión | LoginView, LogoutView por POST con CSRF y registro de cuentas propias. Se conservan las redirecciones del panel. |
| 8. Permisos | Consulta pública; escritura con sesión mediante IsAuthenticatedOrReadOnly. |
| 9. Estilo | Diseño RCKTCRUD compartido, Bootstrap local, modo oscuro y vista móvil, incluida la API. |
| 10. README | Instalación en macOS/Linux y Windows, cuentas propias y tabla de endpoints. |
| 11. ZIP | `scripts/empaquetar.py` genera una SQLite independiente con ejemplos y sin cuentas compartidas. |

## Comprobación manual

1. Ejecutar la configuración portátil siguiendo el README.
2. Sin sesión, abrir `/`, `/api/datos/` y `/api/datos/?format=json`. Deben permitir consultar.
3. Crear una cuenta propia o entrar con el administrador creado durante la instalación.
4. En `/api/datos/`, crear un registro con nombre, valor y estado activo. Confirmar que aparece en `/` y en el administrador.
5. Abrir `/api/datos/<id>/` usando el ID devuelto: cambiar el valor y el estado con PUT. DELETE debe mostrar confirmación antes de eliminarlo.
6. Enviar un nombre vacío: respuesta 400. Consultar el ID eliminado: 404.
7. Cerrar sesión y comprobar que desaparecen los formularios de escritura. Una petición de escritura sin sesión debe responder 403.

## Diferencias deliberadas respecto del ejemplo

- Para usar TiDB localmente instalo `requirements-vercel.txt`, configuro la conexión y defino `USE_TIDB=1`.
- No se incluye un usuario ni contraseña común en el ZIP o el repositorio. Cada persona crea su cuenta; esto mantiene la decisión de retirar la demo.
- Los formularios HTML administrativos exigen permisos de administrador. La API sigue la regla de la guía: cualquier usuario autenticado puede modificar.
- Los datos del ZIP son ejemplos públicos, no una exportación de TiDB. No se trasladan usuarios, perfiles, fotos ni sesiones reales.
