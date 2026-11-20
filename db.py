"""Acceso a Oracle exclusivamente mediante procedimientos almacenados."""
import os
from contextlib import contextmanager

import oracledb
from dotenv import load_dotenv

load_dotenv()
_pool = None


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value or value.startswith("<"):
        raise RuntimeError(f"Falta configurar {name} en .env")
    return value


def pool():
    global _pool
    if _pool is None:
        options = dict(
            user=_required("DB_USUARIO"), password=_required("DB_CONTRASENA"),
            dsn=_required("DB_DSN"), config_dir=_required("WALLET_DIR"),
            wallet_location=_required("WALLET_DIR"),
            min=1, max=4, increment=1,
        )
        # Los wallets con cwallet.sso, como el usado por SQL Developer, no exigen contraseña.
        wallet_password = os.getenv("WALLET_CONTRASENA")
        if wallet_password and not wallet_password.startswith("<"):
            options["wallet_password"] = wallet_password
        _pool = oracledb.create_pool(**options)
    return _pool


@contextmanager
def connection():
    con = pool().acquire()
    try:
        yield con
    finally:
        pool().release(con)


def rows_to_dicts(cursor):
    names = [column[0].lower() for column in cursor.description]
    return [dict(zip(names, row)) for row in cursor]


def call(name: str, values=None, *, with_rows=False, with_result=False):
    """Ejecuta `paquete.procedimiento`; las salidas se declaran al final según el manual."""
    values = list(values or [])
    with connection() as con:
        cursor = con.cursor()
        output_cursor = cursor.var(oracledb.CURSOR) if with_rows else None
        output_result = cursor.var(oracledb.NUMBER) if with_result else None
        parameters = values + ([output_cursor] if with_rows else []) + ([output_result] if with_result else [])
        cursor.callproc(name, parameters)
        response = {}
        if with_rows:
            returned = output_cursor.getvalue()
            response["filas"] = rows_to_dicts(returned)
            returned.close()
        if with_result:
            response["resultado"] = int(output_result.getvalue() or 0)
        return response


def test_connection():
    """Comprueba que puede invocar un procedimiento real, sin escribir SELECT en Python."""
    return call("pkg_catalogos.pd_listar_estados_registro", with_rows=True)


def message_from_error(error: Exception) -> str:
    return str(error).split("\n", 1)[0]


if __name__ == "__main__":
    try:
        print(f"Conexion correcta con Oracle ({len(test_connection()['filas'])} estados).")
    except Exception as exc:
        print(f"No se pudo conectar: {message_from_error(exc)}")
        raise SystemExit(1)
