# Instalación por etapas

## Etapa 1 - Preparación local

Instale Python 3.11 o superior, cree el entorno virtual e instale `requirements.txt`. Copie `.env.example` a `.env`; complete valores locales sin comillas salvo que una contraseña tenga espacios. Descomprima el wallet dentro de `wallet/`, de forma que `wallet/tnsnames.ora` exista directamente.

Antes de continuar, ejecute `git status`: ni `.env` ni `wallet/` deben aparecer.

## Etapa 2 - Base de datos

Abra SQL Developer con el usuario del proyecto y el wallet local. Ejecute `database/00_install.sql` con **F5**. El orden crea las 14 tablas, secuencias, catálogos mínimos, vistas, funciones, paquetes y triggers. Al final consulte objetos inválidos:

```sql
select object_name, object_type, status
from user_objects
where status <> 'VALID';
```

No ejecute el instalador sobre una base ya poblada: los `CREATE` fallarán si los objetos existen. Para reiniciar en Oracle, prepare antes un script de eliminación revisado y aprobado, o cree un usuario de laboratorio nuevo.

## Etapa 3 - Verificación de conexión

Ejecute `python db.py`. La prueba llama `pkg_catalogos.pd_listar_estados_registro`; no emite un `SELECT` desde Python. Un resultado correcto confirma red, wallet, credenciales, Oracle y ejecución de un procedimiento.

## Etapa 4 - API Flask

Ejecute `python app.py`. Compruebe `GET /health` y después los catálogos, por ejemplo `GET /api/catalogos/prioridades`. Para iniciar sesión use `POST /api/login` con JSON `{"correo":"...", "password":"..."}`. No hay usuarios de demostración ni contraseñas preinstaladas en este reinicio.

## Etapa 5 - Evidencia para la entrega

Guarde capturas de la salida de `python db.py`, de objetos válidos en SQL Developer y de al menos una ruta de Flask funcionando. Genere el diccionario de datos desde SQL Developer después de instalar el esquema. No incluya `.env`, wallet, claves ni capturas con secretos.
