import os

from flask import Flask, jsonify, request, session
import db

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "solo-desarrollo-no-usar-en-produccion")


@app.get("/health")
def health():
    try:
        return jsonify(ok=True, estados=len(db.test_connection()["filas"]))
    except Exception as exc:
        return jsonify(ok=False, mensaje=db.message_from_error(exc)), 503


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    if not data.get("correo") or not data.get("password"):
        return jsonify(ok=False, mensaje="Correo y contrasena son obligatorios."), 400
    try:
        response = db.call("pkg_sesion.pd_iniciar_sesion", [data["correo"], data["password"]], with_rows=True, with_result=True)
        if response["resultado"] != 1:
            return jsonify(ok=False, mensaje="Credenciales invalidas o usuario inactivo."), 401
        user = response["filas"][0]
        session["usuario"] = user
        return jsonify(ok=True, usuario=user)
    except Exception as exc:
        return jsonify(ok=False, mensaje=db.message_from_error(exc)), 500


@app.get("/api/catalogos/<nombre>")
def list_catalog(nombre):
    procedures = {
        "departamentos": "pkg_catalogos.pd_listar_departamentos",
        "roles": "pkg_catalogos.pd_listar_roles",
        "mesas": "pkg_catalogos.pd_listar_mesas_ayuda",
        "tipos-caso": "pkg_catalogos.pd_listar_tipos_caso",
        "categorias": "pkg_catalogos.pd_listar_categorias",
        "prioridades": "pkg_catalogos.pd_listar_prioridades",
        "estados-caso": "pkg_catalogos.pd_listar_estados_caso",
    }
    procedure = procedures.get(nombre)
    if procedure is None:
        return jsonify(ok=False, mensaje="Catalogo no reconocido."), 404
    try:
        return jsonify(ok=True, **db.call(procedure, with_rows=True))
    except Exception as exc:
        return jsonify(ok=False, mensaje=db.message_from_error(exc)), 500


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
