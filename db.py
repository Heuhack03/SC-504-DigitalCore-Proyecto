
"""Acceso a Oracle exclusivamente mediante procedimientos almacenados."""

import os
from contextlib import contextmanager

import oracledb
from dotenv import load_dotenv

load_dotenv()


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value or value.startswith("<"):
        raise RuntimeError(f"Falta configurar {name} en .env")
    return value


def connection_options():
    """Configuración de conexión local; no guarda ni imprime secretos."""
    options = dict(
        user=_required("DB_USUARIO"),
        password=_required("DB_CONTRASENA"),
        dsn=_required("DB_DSN"),
        config_dir=_required("WALLET_DIR"),
        wallet_location=_required("WALLET_DIR"),
    )

    wallet_password = os.getenv("WALLET_CONTRASENA")
    if wallet_password and not wallet_password.startswith("<"):
        options["wallet_password"] = wallet_password

    return options


@contextmanager
def connection():
    """Abre una conexión directa con Oracle."""
    con = oracledb.connect(**connection_options())

    try:
        yield con
    finally:
        con.close()


def rows_to_dicts(cursor):
    names = [column[0].lower() for column in cursor.description]
    return [dict(zip(names, row)) for row in cursor]

def _set_user_context(cursor, user_id):
    """Establece el identificador del usuario en la sesión Oracle."""

    if isinstance(user_id, bool):
        raise ValueError("El identificador debe ser numérico.")

    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        raise ValueError("El identificador debe ser un número entero.")

    if user_id <= 0:
        raise ValueError("El identificador debe ser un entero positivo.")

    result = cursor.var(oracledb.NUMBER)

    cursor.callproc(
        "pkg_sesion.pd_establecer_contexto",
        [user_id, result]
    )

    if int(result.getvalue() or 0) != 1:
        raise RuntimeError(
            "No se pudo establecer el contexto del usuario."
        )



def call(
    name: str,
    values=None,
    *,
    with_rows=False,
    with_result=False,
    commit=False,
    user_id=None
):
    """
    Ejecuta un procedimiento almacenado.

    user_id:
        Identificador del usuario autenticado. Cuando se proporciona,
        establece el contexto de sesión en Oracle.
    """

    values = list(values or [])
    procedure = name.strip().lower()

    numeric_cursor_procedures = {
        "pkg_casos.pd_listar_casos_solicitante",
        "pkg_casos.pd_listar_cola_mesa",
    }

    with connection() as con:
        cursor = con.cursor()

        try:
            if user_id is not None:
                _set_user_context(cursor, user_id)

            output_cursor = (
                cursor.var(oracledb.CURSOR) if with_rows else None
            )

            output_result = (
                cursor.var(oracledb.NUMBER) if with_result else None
            )

            if procedure in numeric_cursor_procedures:
                if not with_rows or with_result or len(values) != 1:
                    raise ValueError(
                        f"Parámetros incorrectos para {procedure}"
                    )

                if isinstance(values[0], bool):
                    raise ValueError("El identificador debe ser numérico.")

                try:
                    procedure_user_id = int(values[0])
                except (TypeError, ValueError):
                    raise ValueError(
                        "El identificador debe ser un número entero."
                    )

                if procedure_user_id <= 0:
                    raise ValueError(
                        "El identificador debe ser un entero positivo."
                    )

                statement = (
                    f"BEGIN {procedure}({procedure_user_id}, :out_cursor); END;"
                )

                cursor.execute(
                    statement,
                    {"out_cursor": output_cursor}
                )

            else:
                parameters = (
                    values
                    + ([output_cursor] if with_rows else [])
                    + ([output_result] if with_result else [])
                )

                cursor.callproc(name, parameters)

            response = {}

            if with_rows:
                returned = output_cursor.getvalue()
                try:
                    response["filas"] = rows_to_dicts(returned)
                finally:
                    returned.close()

            if with_result:
                response["resultado"] = int(
                    output_result.getvalue() or 0
                )

            if commit:
                con.commit()

            return response

        except Exception:
            con.rollback()
            raise

        finally:
            cursor.close()


def test_connection():
    return call(
        "pkg_catalogos.pd_listar_estados_registro",
        with_rows=True
    )


def message_from_error(error: Exception) -> str:
    return str(error)


if __name__ == "__main__":
    try:
        print(
            f"Conexion correcta con Oracle "
            f"({len(test_connection()['filas'])} estados)."
        )
    except Exception as exc:
        print(f"No se pudo conectar: {message_from_error(exc)}")
        raise SystemExit(1)
