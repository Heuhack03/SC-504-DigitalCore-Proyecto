"""Validaciones locales: no requieren cuenta, wallet ni conexión Oracle."""
from pathlib import Path
import ast
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "database"

schema = (DATABASE / "01_schema.sql").read_text()
assert len(re.findall(r"create table", schema, re.I)) == 14, "El modelo debe conservar 14 tablas"
assert len(re.findall(r"create sequence", (DATABASE / "02_sequences.sql").read_text(), re.I)) >= 13
assert len(re.findall(r"create or replace view", (DATABASE / "04_views.sql").read_text(), re.I)) >= 5
assert len(re.findall(r"create or replace function", (DATABASE / "05_functions.sql").read_text(), re.I)) >= 8
packages = (DATABASE / "06_packages.sql").read_text()
assert len(re.findall(r"\bcursor c_", packages, re.I)) >= 8
assert "pd_crear_caso" in packages and "pd_iniciar_sesion" in packages

for filename in (ROOT / "app.py", ROOT / "db.py"):
    ast.parse(filename.read_text(), filename=str(filename))

assert ".execute(" not in (ROOT / "app.py").read_text()
assert ".execute(" not in (ROOT / "db.py").read_text()
print("OK: modelo, objetos mínimos y Python verificados estáticamente.")
