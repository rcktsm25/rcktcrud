# RCKTCRUD en Vercel

Para la evaluación local uso SQLite. Para Vercel preparo un ZIP aparte que usa TiDB. Los datos y usuarios locales quedan en mi computador.

## Crear el ZIP

Desde la carpeta del proyecto ejecuto `venv/bin/python scripts/empaquetar_vercel.py`. El archivo queda en `output/entregas/RCKTCRUD_vercel.zip`. El ZIP ya incluye las dependencias de TiDB y no necesita la carpeta venv.

## Configurar Vercel

Uso el ZIP de Vercel, sin subir la carpeta completa del proyecto. En el proyecto de Vercel configuro las siguientes variables para el entorno que voy a probar. Si el primer build se ejecuta antes de configurarlas, debo volver a desplegarlo después de guardarlas.

| Variable | Valor |
| --- | --- |
| DJANGO_SECRET_KEY | Una clave nueva que genero con `python3 -c "import secrets; print(secrets.token_urlsafe(64))"` |
| TIDB_DATABASE | NAME de config/conexion.local.json |
| TIDB_HOST | HOST |
| TIDB_USER | USER |
| TIDB_PASSWORD | PASSWORD |
| TIDB_PORT | PORT, por defecto 4000 |
| DJANGO_ALLOWED_HOSTS | Opcional para dominios adicionales. Solo nombres de dominio separados por coma, sin https:// ni rutas. |

Dejo habilitadas las variables de sistema de Vercel para detectar los dominios del proyecto. Si no están disponibles, indico el dominio exacto con DJANGO_ALLOWED_HOSTS. No publico el archivo de conexión ni comparto la clave.

## Comprobar la vista previa

Reviso la tabla en `/`, los estilos, `/login/` y `/api/datos/?format=json`. La cuenta de la evaluación local no se transfiere. El despliegue no ejecuta migraciones ni carga ejemplos.

Antes de dar acceso público, tengo presente que cualquiera puede registrarse y que la API permite a cualquier usuario con sesión cambiar o eliminar registros. Para una demostración uso una base con datos de prueba y mantengo restringido el acceso a la vista previa.
