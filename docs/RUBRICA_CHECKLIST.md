# Checklist priorizado contra la rúbrica de Avance 2

| Prioridad | Criterio | Estado actual | Siguiente evidencia |
| --- | --- | --- | --- |
| P0 | Conexión Python-Oracle segura | Código implementado; no verificada sin acceso | Ejecutar `python db.py` localmente y guardar salida sin secretos |
| P0 | Sin SQL directo en Python | Implementado en la capa actual | Revisar cada nueva ruta antes de agregarla |
| P0 | 50% funcional del proyecto | Parcial | Completar y probar CRUD por procedimiento para los catálogos faltantes y flujos de casos |
| P0 | Procedimientos, vistas, funciones y cursores | Base implementada | Compilar y probar cada objeto en SQL Developer |
| P0 | Diccionario de datos | Pendiente | Generarlo desde el esquema instalado |
| P1 | Código versionado y aportes | Pendiente de nuevo repositorio | Crear repositorio privado, primer commit sin secretos y otorgar acceso docente |
| P1 | Historial y auditoría inmutables | Implementado; no verificado | Probar `UPDATE` y `DELETE` fallidos en ambas tablas |
| P1 | Validación gestor-mesa y SLA | Implementado; no verificado | Casos de prueba positivo y negativo |
| P2 | Interfaz de defensa final | API mínima disponible | Construir pantallas y probar recorridos por rol |

La rúbrica enumera como referencia 25 procedimientos, 10 vistas, 15 funciones, 10 paquetes, 5 triggers y 15 cursores para el proyecto completo; para este avance solicita el equivalente aproximado del 50%, pero aclara que se evalúa la calidad y funcionalidad necesarias, no solo contar objetos. Priorice siempre la prueba real y el CRUD por procedimiento.
