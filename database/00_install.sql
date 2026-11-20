-- DigitalCore SC-504. Ejecute con F5 / Run Script en SQL Developer.
-- Requiere conectarse con el usuario propio del proyecto, no con ADMIN.
whenever sqlerror exit sql.sqlcode rollback

@@01_schema.sql
@@02_sequences.sql
@@03_seed_data.sql
@@04_views.sql
@@05_functions.sql
@@06_packages.sql
@@07_triggers.sql

prompt Instalacion finalizada. Revise errores de compilacion con:
prompt select object_name, object_type, status from user_objects where status <> 'VALID';
