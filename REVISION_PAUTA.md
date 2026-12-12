# Revisión de la pauta — Evaluación N.º 2

Proyecto: **RCKTCRUD · RCKTDEV**. Revisión: 11 de diciembre de 2026.

| Requisito | Resultado | Dónde comprobarlo |
| --- | --- | --- |
| Django con base propia en TiDB Cloud | Verificado: base `mi_crud`, conexión real | `config/settings.py` y conexión local excluida de Git |
| `django_tidb`, puerto 4000 y TLS | Verificado; ver nota del controlador debajo | `DATABASES`, `MYSQL_OPTIONS` y consulta `SHOW STATUS LIKE 'Ssl_cipher'` |
| Tablas creadas con migraciones | Aplicadas en TiDB | `miapp/migrations/0001_initial.py` y `0002_producto_dato_activo_dato_fecha_creacion.py` |
| Dos tablas propias | `Dato` y `Producto` | `miapp/models.py` |
| Al menos un modelo con cuatro campos de distintos tipos | `Dato`: texto, entero, fecha/hora y booleano, además del ID | `miapp/models.py` |
| Cinco filas de ejemplo en la principal | Seis en la fixture; ocho registros totales en la nube tras agregar ejemplos | `datos.json` |
| Dos modelos registrados en admin | Verificado | `miapp/admin.py` |
| Botón «Ir al administrador» | Visible en el menú con sesión iniciada | `miapp/templates/miapp/base.html` |
| CRUD con cuatro vistas y plantillas propias | Verificado | `views.py`, `urls.py` y templates |
| POST, CSRF y redirección después de guardar/eliminar | Verificado con pruebas | Vistas y formularios |
| Confirmación antes de eliminar | Modal o página de confirmación; GET no borra | `lista.html`, `eliminar.html` |
| LoginView y LogoutView | Verificado; cierre por POST | `miapp/urls.py` |
| `@login_required` | En el panel, listar, crear, editar y eliminar | `miapp/views.py` |
| `user.is_authenticated` | Menú distinto según la sesión | `base.html` |
| Dato propio en `request.session` | Contador de visitas visible en el panel | `panel()` y tarjeta de visitas |
| Interfaz compartida mediante `base.html` | Todas las páginas propias la heredan | Templates |
| README con seis apartados | Cinco apartados; uso de IA omitido por decisión del autor | `README.md` |
| Cuenta de prueba | `rckt_demo`, de consulta; para evaluar cambios se usa un administrador | README y comando `preparar_demo` |
| Registro de uso de IA | Omitido por decisión del autor; requisito pendiente | README |
| Captura real del SQL Editor de TiDB | Guardada: muestra `miapp_dato` y `miapp_producto` | `capturas/tidb-sql-editor.png`, incluida en el README |
| Entrega sin `venv` ni contraseña de TiDB | `.gitignore` preparado y contraseña fuera del código compartido | `config/conexion.ejemplo.json` usa `xxxx` |
| ZIP `Apellido_Nombre_Eva2.zip` | Omitido por decisión del autor: entregará un TXT con enlace al repositorio | Confirmar que el docente acepta este formato alternativo |

## Detalle del controlador de MySQL

La pauta pide `mysqlclient` y `ssl_mode="REQUIRED"`. Ambos están configurados para el controlador nativo. La instalación local de mysqlclient tiene un error de biblioteca (`_mysql_affected_rows`). Para que la aplicación siga funcionando en este Mac, se usa PyMySQL como alternativa al fallar el import, con verificación del certificado TLS y del nombre del servidor. Este controlador no acepta `ssl_mode`, por lo que usa un contexto SSL. La conexión real devolvió `TLS_AES_128_GCM_SHA256`.

No marco esa alternativa como una coincidencia literal con el parámetro de mysqlclient: cumple el cifrado, pero la diferencia de controlador está documentada para la revisión.

## Comprobaciones realizadas

- 28 pruebas Django aprobadas en una base temporal: CRUD, validación, sesiones, autenticación, registro, CSRF, HTML escapado, 404 y administrador.
- Migración aplicada en TiDB sin eliminar los registros existentes.
- Conexión TLS y existencia de `miapp_dato` y `miapp_producto` verificadas.
- Revisión con navegador de la búsqueda, confirmación, creación, edición, eliminación, ayuda y diseño responsive.
- Vista general (`/`) y Mis registros (`/registros/`) tienen páginas independientes.
- El administrador conserva los formularios y permisos de Django con el estilo del proyecto; el tema claro u oscuro se comparte con el CRUD.

## Antes de entregar

La captura del SQL Editor ya está incluida en el README. El formato de entrega por repositorio es una elección del autor; la pauta original indica ZIP. La diferencia entre mysqlclient y la alternativa local PyMySQL queda explicada arriba.

El perfil con foto y las notificaciones se agregaron por solicitud del autor. La migración `0003_notificacion_perfil` añade dos tablas auxiliares sin reemplazar los modelos de la pauta. Las cuentas normales consultan; el CRUD de escritura se evalúa con una cuenta de administrador.
