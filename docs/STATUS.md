# Estado de reconstrucción - Avance 2

## Implementado

- Estructura limpia para Flask, `python-oracledb` y Oracle Cloud, con exclusión explícita de secretos.
- Modelo físico de 14 tablas del diagrama aprobado, restricciones, relaciones y secuencias.
- Datos iniciales no sensibles para catálogos.
- Cinco vistas, ocho funciones de apoyo para SLA y hash, procedimientos de sesión, catálogos, usuarios y flujo de casos.
- Ocho cursores explícitos en `pkg_casos`, más cursores de salida `SYS_REFCURSOR` para consultas de la aplicación.
- Reglas clave: categoría inmutable por ausencia de procedimiento de cambio; asignación del gestor a la misma mesa; encuesta solo tras cierre; historial y auditoría protegidos contra actualización o eliminación.
- Interfaz Flask para iniciar sesión, consultar prioridades, ver casos activos propios y registrar casos; usa únicamente procedimientos almacenados mediante `db.py`.

## Probado localmente

- Sintaxis Python mediante análisis AST.
- Presencia estática de 14 tablas, 13 secuencias, 5 vistas, 8 funciones y 8 cursores.
- Ausencia de llamadas `.execute()` en `app.py` y `db.py`; la integración usa `cursor.callproc()`.

## Pendiente de verificar en Oracle

- Compilación real de SQL/PLSQL con la versión y permisos del usuario Oracle Cloud.
- Conexión real con wallet y credenciales locales.
- Pruebas transaccionales de cada procedimiento, errores de negocio, triggers y auditoría.
- CRUD restante de los catálogos que todavía no tienen procedimientos propios de alta, modificación y desactivación; se debe completar antes de la defensa para cumplir el CRUD de las 14 tablas.
- Pantallas completas de mantenimiento, casos, comentarios, encuestas y auditoría.
- Diccionario de datos generado desde SQL Developer y evidencia de ejecución.
