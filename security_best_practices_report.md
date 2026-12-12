# Revisión de seguridad de RCKTCRUD

Revisión: 11 de diciembre de 2026, hora de Chile.

## Resultado

Corregí la falta de autorización en el CRUD, retiré la clave pública de desarrollo y separé la configuración local de producción. Las cuentas normales solo consultan; los administradores necesitan el permiso de cada acción. El perfil y las notificaciones también requieren sesión y protección CSRF para sus cambios.

La revisión cubre código, configuración, pruebas automatizadas y navegador local. No certifica cumplimiento completo de OWASP ASVS ni sustituye una prueba de penetración del alojamiento. El uso local está verificado; quedan controles de publicación pendientes.

## Hallazgos de prioridad alta

### SEC-01 — Modificación de registros por cualquier usuario registrado — corregido

**Evidencia:** antes, las vistas solo exigían iniciar sesión. Ahora `miapp/permissions.py:11` y `miapp/views.py:36` comprueban cuenta activa, acceso de administrador y permiso por acción.

**Impacto anterior:** una cuenta creada desde el registro público podía alterar o borrar datos compartidos entrando directamente a la URL.

**Corrección:** bloqueo 403 en el servidor, acciones ocultas para usuarios de consulta y pruebas de GET/POST sin permisos. Un administrador sin el permiso de la acción tampoco puede ejecutarla. El registro público no acepta privilegios enviados manualmente.

### SEC-02 — Configuración de desarrollo insegura si se publicaba tal cual — corregido en código; despliegue pendiente

**Evidencia:** `config/settings.py:39`. Antes existían `DEBUG=True` fijo y una clave de desarrollo conocida.

**Impacto:** publicar esa configuración podía exponer detalles internos y debilitar la firma de datos.

**Corrección:** clave local aleatoria en un archivo privado excluido de Git. En `DJANGO_ENV=production` exijo una clave privada y dominios explícitos; desactivo DEBUG, activo redirección HTTPS y cookies Secure. Un valor de entorno desconocido impide arrancar. La rotación local invalida las sesiones anteriores.

**Pendiente:** activar ese entorno en el alojamiento, configurar HTTPS y un servidor WSGI/ASGI adecuado. La confianza en cabeceras de proxy debe ajustarse al proveedor real, nunca habilitarse a ciegas. Véase la [lista de despliegue de Django](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/).

### SEC-03 — Credenciales administrativas compartidas — pendiente antes de publicar

**Evidencia:** durante la sesión se asignó, por instrucción del autor, la misma contraseña sencilla a los dos superusuarios. No reproduzco la contraseña en este informe ni la agrego al código.

**Impacto:** acertar una sola contraseña daría acceso completo al administrador.

**Acción:** cambiarla por claves largas, distintas y privadas antes de exponer el servicio. No las volví a cambiar sin una nueva indicación del autor. Desactivar la cuenta `rckt_demo` en producción: su contraseña es pública para la evaluación y aunque solo consulta, permite leer datos y modificar su propio perfil.

### SEC-04 — Falta de límites de intentos de acceso — pendiente de despliegue

**Evidencia:** `miapp/urls.py:16` usa LoginView y `config/urls.py:21` monta el administrador estándar; no hay limitador de intentos configurado en el proyecto. El registro público tampoco tiene límite por cliente.

**Impacto:** si se publica así, permite intentos automatizados de contraseñas y creación masiva de cuentas.

**Acción:** aplicar límites comprobables a `/login/`, `/admin/login/` y `/registro/` en el proxy o con un mecanismo que comparta estado entre procesos. Proteger el administrador con controles adicionales del alojamiento. No instalé un bloqueo improvisado en memoria que dejara de funcionar con varios procesos.

## Hallazgos de prioridad media y controles pendientes

### SEC-05 — Credenciales y privilegios de la base de datos — revisión del proveedor pendiente

**Evidencia:** `config/settings.py:127` carga la conexión privada o variables de entorno; `.gitignore` excluye `config/conexion.local.json` y `config/secret.local.key`. No publico sus valores.

La conexión actual mediante PyMySQL verifica certificado y nombre del servidor. La rama nativa de mysqlclient utiliza `ssl_mode="REQUIRED"`: exige cifrado, pero por sí sola no garantiza validación de identidad. Esta diferencia también está documentada en `REVISION_PAUTA.md`.

**Acción:** antes de desplegar, verificar los permisos reales de la cuenta TiDB y usar privilegios mínimos; revisar certificado e identidad con el controlador que se ejecute. Rotar credenciales si alguna vez se compartieron fuera del entorno privado. No modifiqué permisos cloud ni afirmo haber auditado su infraestructura.

### SEC-06 — Defensa adicional del alojamiento — pendiente

**Evidencia:** la comprobación con configuración de producción muestra solo `security.W004`, por ausencia de HSTS. No hay CSP configurada en la aplicación.

HSTS queda pendiente de validar HTTPS en el dominio real. Una CSP debe probarse con los formularios y ventanas relacionadas del administrador antes de aplicarse. También faltan comprobar copias de seguridad/restauración, registros de acceso y límites de tamaño y frecuencia de subida en el proxy. El formulario limita fotos a 2 MB, pero esa validación ocurre después de recibir el archivo.

## Controles verificados

- Sesiones de Django, contraseñas con hash, validadores y formularios con campos explícitos.
- CSRF en cambios y cierre de sesión por POST; GET no elimina registros.
- ORM sin consultas SQL interpoladas en las vistas revisadas.
- Escape de nombres y avisos en plantillas; JavaScript usa nodos y `textContent` para datos variables.
- Cabeceras `X-Frame-Options: DENY` y `X-Content-Type-Options: nosniff`; cookie de sesión HttpOnly y SameSite=Lax.
- `localStorage` conserva únicamente el tema, no credenciales ni sesiones.
- `miapp/forms.py:41`: fotos con formato real JPEG/PNG/WebP, límite de bytes y dimensiones, decodificación y nueva codificación JPEG. No se acepta SVG ni se sirve el original.
- `miapp/views.py:94`: el perfil utiliza exclusivamente `request.user`; solo cambia nombre, apellido y correo del usuario, y descripción/foto de su perfil. No acepta IDs de otras cuentas ni roles.
- `miapp/views.py:116`: foto propia con sesión, tipo fijo `image/jpeg` y `Cache-Control: private, no-store`.
- Lectura de avisos por POST/CSRF y cursor independiente por usuario, sin marcar avisos posteriores al límite enviado.
- `preparar_demo` se bloquea en producción; no desactiva automáticamente una cuenta de demostración preexistente.

## Validación

- 28 pruebas Django aprobadas usando una base temporal, sin modificar los datos de trabajo.
- `manage.py check`: sin errores. Perfil de producción: clave y dominios ausentes bloquean el arranque; queda la advertencia HSTS indicada arriba.
- Pruebas del navegador: botones en ambos temas, movimiento reducido, modal, perfil con foto, menú y campana; revisión a 390, 768 y 1440 píxeles.
- `pip-audit` sobre las nueve distribuciones instaladas, incluidas las dependencias transitivas y Pillow 13.0.0: sin vulnerabilidades conocidas en la consulta. Resultado en `capturas/auditoria-dependencias.json`. Esto no descarta vulnerabilidades desconocidas ni audita código JavaScript.
- Bootstrap 5.3.9 se sirve localmente. La [publicación oficial](https://blog.getbootstrap.com/2026/11/11/bootstrap-5-3-9/) confirma esta versión y la [base consultada de Snyk](https://security.snyk.io/package/npm/bootstrap) no indica vulnerabilidades conocidas para ella en esta revisión.

No desplegué el sitio en Internet ni realicé ataques contra TiDB o servicios externos.
