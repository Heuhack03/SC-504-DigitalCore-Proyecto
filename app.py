import os
from functools import wraps

from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, session, url_for
import db

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "solo-desarrollo-no-usar-en-produccion")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False,
)


def save_user_session(row):
    session.clear()
    session["usuario"] = {
        "id_usuario": int(row["id_usuario"]),
        "correo": str(row["correo"]),
        "rol": str(row["rol"]),
        "nombre": str(row["nombre"]),
        "primer_apellido": str(row["primer_apellido"]),
    }
    session.permanent = True
    session.modified = True

def render_dashboard(user):
    try:
        print("PANEL 1: Iniciando carga del dashboard", flush=True)

        print("PANEL 2: Consultando prioridades", flush=True)
        priorities = db.call(
            "pkg_catalogos.pd_listar_prioridades",
            with_rows=True
        )["filas"]
        print(f"PANEL 3: Prioridades obtenidas: {len(priorities)}", flush=True)

        print("PANEL 4: Consultando casos del usuario", flush=True)
        cases = db.call(
    "pkg_casos.pd_listar_casos_solicitante",
    [user["id_usuario"]],
    with_rows=True,
    user_id=user["id_usuario"]
)["filas"]
        print(f"PANEL 5: Casos obtenidos: {len(cases)}", flush=True)

        print("PANEL 6: Renderizando dashboard.html", flush=True)

        response = render_template(
            "dashboard.html",
            prioridades=priorities,
            casos=cases,
            usuario=user,
        )

        print("PANEL 7: Dashboard renderizado correctamente", flush=True)
        return response

    except Exception as exc:
        print(f"ERROR DASHBOARD: {repr(exc)}", flush=True)

        flash(db.message_from_error(exc), "error")

        return render_template(
            "dashboard.html",
            prioridades=[],
            casos=[],
            usuario=user,
        )


def active_user():
    if getattr(g, "usuario", None):
        return g.usuario

    if "usuario" in session:
        g.usuario = session["usuario"]
        return g.usuario

    return None


@app.context_processor
def inject_active_user():
    return {"usuario": active_user()}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if active_user() is None:
            flash("Inicia sesión para continuar.", "warning")
            return redirect(url_for("login_page"))
        return view(*args, **kwargs)

    return wrapped


@app.get("/")
def index():
    return redirect(url_for("login_page"))


@app.route("/casos/rapido", methods=["GET", "POST"])
def quick_case():
    try:
        catalogs = {
            "tipos": db.call("pkg_catalogos.pd_listar_tipos_caso", with_rows=True)["filas"],
            "categorias": db.call("pkg_catalogos.pd_listar_categorias", with_rows=True)["filas"],
            "prioridades": db.call("pkg_catalogos.pd_listar_prioridades", with_rows=True)["filas"],
            "usuarios": db.call("pkg_casos.pd_listar_usuarios", with_rows=True)["filas"],
        }
    except Exception as exc:
        return render_template("quick_case.html", error=db.message_from_error(exc), tipos=[], categorias=[], prioridades=[], usuarios=[])

    if request.method == "POST":
        try:
            response = db.call(
                "pkg_casos.pd_crear_caso",
                [int(request.form["tipo"]), int(request.form["categoria"]), int(request.form["prioridad"]), int(request.form["solicitante"]), request.form["titulo"].strip(), request.form["descripcion"].strip()],
                with_result=True,
            )
            if response["resultado"] == 1:
                return render_template("quick_case.html", success="Caso registrado correctamente.", **catalogs)
            return render_template("quick_case.html", error="No se confirmó el registro.", **catalogs)
        except Exception as exc:
            return render_template("quick_case.html", error=db.message_from_error(exc), **catalogs)
    return render_template("quick_case.html", **catalogs)


@app.route("/login", methods=["GET", "POST"])
def login_page():

    if request.method == "POST":
        print("DIAGNOSTICO 1: Solicitud POST recibida", flush=True)

        correo = request.form.get("correo", "").strip()
        password = request.form.get("password", "")

        if not correo or not password:
            flash("Ingresa tu correo y contraseña.", "error")
        else:
            try:
                print("DIAGNOSTICO 2: Ejecutando procedimiento de login", flush=True)

                response = db.call(
                    "pkg_sesion.pd_iniciar_sesion",
                    [correo, password],
                    with_rows=True,
                    with_result=True
                )

                print("DIAGNOSTICO 3: Procedimiento finalizado", flush=True)
                print(f"Resultado de autenticacion: {response['resultado']}", flush=True)

                if response["resultado"] == 1:

                    save_user_session(response["filas"][0])

                    print("DIAGNOSTICO 4: Sesion guardada", flush=True)

                    return render_dashboard(session["usuario"])

                flash("Credenciales inválidas o usuario inactivo.", "error")

            except Exception as exc:
                print(f"ERROR LOGIN: {repr(exc)}", flush=True)
                flash(db.message_from_error(exc), "error")

    return render_template("login.html")


@app.post("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada.", "info")
    return redirect(url_for("login_page"))


@app.get("/demo")
def demo_access():
    if not app.debug:
        abort(404)
    try:
        users = db.call("pkg_casos.pd_listar_usuarios", with_rows=True)["filas"]
        if not users:
            flash("Primero cree un usuario mediante el procedimiento de usuarios.", "warning")
            return redirect(url_for("login_page"))
        save_user_session(users[0])
        return render_dashboard(session["usuario"])
    except Exception as exc:
        flash(db.message_from_error(exc), "error")
        return redirect(url_for("login_page"))


@app.get("/panel")
@login_required
def dashboard():
    return render_dashboard(active_user())

def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        user = active_user()

        if user.get("rol", "").strip().upper() != "ADMINISTRADOR":
            flash("No tienes permisos para administrar catálogos.", "error")
            return redirect(url_for("dashboard"))

        return view(*args, **kwargs)

    return wrapped


def gestor_required(view):
    """Restringe una ruta al personal con rol GESTOR."""
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        user = active_user()

        if user.get("rol", "").strip().upper() != "GESTOR":
            flash("No tienes permisos para acceder a la cola de trabajo.", "error")
            return redirect(url_for("dashboard"))

        return view(*args, **kwargs)

    return wrapped


def get_gestor_mesa_id(user_id):
    """Obtiene el ID de mesa asociado al gestor desde los catálogos de BD.

    pd_listar_usuarios devuelve el nombre de la mesa, mientras que
    pd_listar_mesas_ayuda devuelve su identificador y nombre.
    """
    usuarios = db.call(
        "pkg_casos.pd_listar_usuarios",
        with_rows=True
    )["filas"]
    gestor = next(
        (fila for fila in usuarios if int(fila["id_usuario"]) == int(user_id)),
        None
    )

    if gestor is None:
        raise ValueError("No se encontró el usuario autenticado.")

    if str(gestor.get("estado", "")).strip().upper() != "ACTIVO":
        raise ValueError("El usuario no se encuentra activo.")

    nombre_mesa = str(gestor.get("mesa") or "").strip()
    if not nombre_mesa:
        raise ValueError("El gestor no tiene una mesa de ayuda asignada.")

    mesas = db.call(
        "pkg_catalogos.pd_listar_mesas_ayuda",
        with_rows=True
    )["filas"]
    mesa = next(
        (fila for fila in mesas
         if str(fila.get("nombre", "")).strip() == nombre_mesa
         and str(fila.get("estado", "")).strip().upper() == "ACTIVO"),
        None
    )

    if mesa is None:
        raise ValueError("La mesa asignada al gestor no está activa o no existe.")

    return int(mesa["id_mesa"])

@app.get("/gestor/cola")
@gestor_required
def work_queue():
    user = active_user()

    try:
        id_mesa = get_gestor_mesa_id(user["id_usuario"])
        response = db.call(
            "pkg_casos.pd_listar_cola_mesa",
            [id_mesa],
            with_rows=True,
            user_id=user["id_usuario"]
        )
        return render_template(
            "work_queue.html",
            casos=response["filas"],
            usuario=user
        )
    except Exception as exc:
        flash(db.message_from_error(exc), "error")
        return render_template("work_queue.html", casos=[], usuario=user)


@app.post("/casos/<int:id_caso>/tomar")
@gestor_required
def take_case(id_caso):
    user = active_user()

    try:
        id_mesa = get_gestor_mesa_id(user["id_usuario"])
        response = db.call(
            "pkg_casos.pd_listar_cola_mesa",
            [id_mesa],
            with_rows=True,
            user_id=user["id_usuario"]
        )
        caso = next(
            (fila for fila in response["filas"]
             if int(fila["id_caso"]) == id_caso),
            None
        )

        if caso is None:
            flash("El caso no está disponible en la cola de tu mesa.", "error")
            return redirect(url_for("work_queue"))

        if str(caso.get("gestor") or "").strip():
            flash("Este caso ya tiene un gestor asignado.", "warning")
            return redirect(url_for("work_queue"))

        result = db.call(
            "pkg_casos.pd_tomar_caso",
            [id_caso, user["id_usuario"]],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if result["resultado"] == 1:
            flash("El caso fue asignado correctamente a tu usuario.", "success")
        else:
            flash("No se pudo tomar el caso.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("work_queue"))


@app.route("/casos/nuevo", methods=["GET", "POST"])
@login_required
def new_case():
    user = active_user()
    try:
        catalogs = {
            "tipos": db.call("pkg_catalogos.pd_listar_tipos_caso", with_rows=True)["filas"],
            "categorias": db.call("pkg_catalogos.pd_listar_categorias", with_rows=True)["filas"],
            "prioridades": db.call("pkg_catalogos.pd_listar_prioridades", with_rows=True)["filas"],
        }
    except Exception as exc:
        flash(db.message_from_error(exc), "error")
        catalogs = {"tipos": [], "categorias": [], "prioridades": []}

    if request.method == "POST":
        fields = [request.form.get(name, "").strip() for name in ("tipo", "categoria", "prioridad", "titulo", "descripcion")]
        if not all(fields):
            flash("Completa todos los campos del caso.", "error")
        else:
            try:
                response = db.call(
    "pkg_casos.pd_crear_caso",
    [
        int(fields[0]),
        int(fields[1]),
        int(fields[2]),
        user["id_usuario"],
        fields[3],
        fields[4]
    ],
    with_result=True,
    user_id=user["id_usuario"]
)
                if response["resultado"] == 1:
                    flash("Caso registrado correctamente.", "success")
                    return redirect(url_for("dashboard"))
                flash("No se pudo registrar el caso.", "error")
            except (ValueError, TypeError):
                flash("Selecciona valores válidos en los catálogos.", "error")
            except Exception as exc:
                flash(db.message_from_error(exc), "error")
    return render_template("new_case.html", **catalogs, usuario=user)


@app.get("/casos/<int:id_caso>")
@login_required
def case_detail(id_caso):
    user = active_user()
    role = str(user.get("rol", "")).strip().upper()

    try:
        if role == "GESTOR":
            # Un gestor solo puede consultar casos activos de su propia mesa.
            id_mesa = get_gestor_mesa_id(user["id_usuario"])
            response = db.call(
                "pkg_casos.pd_listar_cola_mesa",
                [id_mesa],
                with_rows=True,
                user_id=user["id_usuario"]
            )
            return_endpoint = "work_queue"
        else:
            # Los demás usuarios conservan el acceso limitado a sus propios casos.
            response = db.call(
                "pkg_casos.pd_listar_casos_solicitante",
                [user["id_usuario"]],
                with_rows=True,
                user_id=user["id_usuario"]
            )
            return_endpoint = "dashboard"

        caso = next(
            (fila for fila in response["filas"] if int(fila["id_caso"]) == id_caso),
            None
        )

        if caso is None:
            flash("El caso no existe o no tienes permiso para consultarlo.", "error")
            return redirect(url_for(return_endpoint))

        return render_template(
            "case_detail.html",
            caso=caso,
            usuario=user,
            return_endpoint=return_endpoint,
            es_gestor=(role == "GESTOR")
        )

    except Exception as exc:
        flash(db.message_from_error(exc), "error")
        return redirect(url_for("work_queue" if role == "GESTOR" else "dashboard"))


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
        save_user_session(user)
        return jsonify(ok=True, usuario=session["usuario"])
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

@app.get("/administracion/departamentos")
@admin_required
def departments():
    user = active_user()

    try:
        response = db.call(
            "pkg_catalogos.pd_listar_departamentos",
            with_rows=True
        )

        return render_template(
            "departments.html",
            departamentos=response["filas"]
        )

    except Exception as exc:
        flash(db.message_from_error(exc), "error")
        return render_template(
            "departments.html",
            departamentos=[]
        )


@app.post("/administracion/departamentos/crear")
@admin_required
def create_department():
    user = active_user()
    nombre = request.form.get("nombre", "").strip()

    if not nombre:
        flash("Ingresa el nombre del departamento.", "error")
        return redirect(url_for("departments"))

    if len(nombre) > 100:
        flash("El nombre no puede superar los 100 caracteres.", "error")
        return redirect(url_for("departments"))

    try:
        response = db.call(
            "pkg_catalogos.pd_crear_departamento",
            [nombre],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Departamento creado correctamente.", "success")
        else:
            flash("No se confirmó la creación del departamento.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("departments"))


@app.post("/administracion/departamentos/<int:id_departamento>/editar")
@admin_required
def update_department(id_departamento):
    user = active_user()
    nombre = request.form.get("nombre", "").strip()

    if not nombre:
        flash("Ingresa el nombre del departamento.", "error")
        return redirect(url_for("departments"))

    if len(nombre) > 100:
        flash("El nombre no puede superar los 100 caracteres.", "error")
        return redirect(url_for("departments"))

    try:
        response = db.call(
            "pkg_catalogos.pd_actualizar_departamento",
            [id_departamento, nombre],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Departamento actualizado correctamente.", "success")
        else:
            flash("No se confirmó la actualización.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("departments"))


@app.post("/administracion/departamentos/<int:id_departamento>/desactivar")
@admin_required
def deactivate_department(id_departamento):
    user = active_user()

    try:
        response = db.call(
            "pkg_catalogos.pd_desactivar_departamento",
            [id_departamento],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Departamento desactivado correctamente.", "success")
        else:
            flash("No se confirmó la desactivación.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("departments"))

@app.post("/administracion/departamentos/<int:id_departamento>/reactivar")
@admin_required
def reactivate_department(id_departamento):
    user = active_user()

    try:
        response = db.call(
            "pkg_catalogos.pd_reactivar_departamento",
            [id_departamento],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Departamento reactivado correctamente.", "success")
        else:
            flash("No se confirmó la reactivación del departamento.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("departments"))


@app.post("/administracion/departamentos/<int:id_departamento>/eliminar")
@admin_required
def delete_department(id_departamento):
    user = active_user()

    try:
        response = db.call(
            "pkg_catalogos.pd_eliminar_departamento",
            [id_departamento],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Departamento eliminado definitivamente.", "success")
        else:
            flash("No se confirmó la eliminación del departamento.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("departments"))


@app.get("/administracion/mesas")
@admin_required
def help_desks():
    try:
        response = db.call(
            "pkg_catalogos.pd_listar_mesas_ayuda",
            with_rows=True
        )

        return render_template(
            "help_desks.html",
            mesas=response["filas"]
        )

    except Exception as exc:
        flash(db.message_from_error(exc), "error")
        return render_template(
            "help_desks.html",
            mesas=[]
        )


@app.post("/administracion/mesas/crear")
@admin_required
def create_help_desk():
    user = active_user()
    nombre = request.form.get("nombre", "").strip()
    descripcion = request.form.get("descripcion", "").strip() or None

    if not nombre:
        flash("Ingresa el nombre de la mesa de ayuda.", "error")
        return redirect(url_for("help_desks"))

    try:
        response = db.call(
            "pkg_catalogos.pd_crear_mesa",
            [nombre, descripcion],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Mesa de ayuda creada correctamente.", "success")
        else:
            flash("No se confirmó la creación de la mesa.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("help_desks"))


@app.post("/administracion/mesas/<int:id_mesa>/editar")
@admin_required
def update_help_desk(id_mesa):
    user = active_user()
    nombre = request.form.get("nombre", "").strip()
    descripcion = request.form.get("descripcion", "").strip() or None

    if not nombre:
        flash("Ingresa el nombre de la mesa de ayuda.", "error")
        return redirect(url_for("help_desks"))

    try:
        response = db.call(
            "pkg_catalogos.pd_actualizar_mesa",
            [id_mesa, nombre, descripcion],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Mesa de ayuda actualizada correctamente.", "success")
        else:
            flash("No se confirmó la actualización.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("help_desks"))


@app.post("/administracion/mesas/<int:id_mesa>/desactivar")
@admin_required
def deactivate_help_desk(id_mesa):
    user = active_user()

    try:
        response = db.call(
            "pkg_catalogos.pd_desactivar_mesa",
            [id_mesa],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Mesa de ayuda desactivada correctamente.", "success")
        else:
            flash("No se confirmó la desactivación.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("help_desks"))


@app.post("/administracion/mesas/<int:id_mesa>/reactivar")
@admin_required
def reactivate_help_desk(id_mesa):
    user = active_user()

    try:
        response = db.call(
            "pkg_catalogos.pd_reactivar_mesa",
            [id_mesa],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Mesa de ayuda reactivada correctamente.", "success")
        else:
            flash("No se confirmó la reactivación.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("help_desks"))


@app.post("/administracion/mesas/<int:id_mesa>/eliminar")
@admin_required
def delete_help_desk(id_mesa):
    user = active_user()

    try:
        response = db.call(
            "pkg_catalogos.pd_eliminar_mesa",
            [id_mesa],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Mesa de ayuda eliminada definitivamente.", "success")
        else:
            flash("No se confirmó la eliminación de la mesa.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("help_desks"))


@app.get("/administracion/categorias")
@admin_required
def categories():
    try:
        categorias = db.call(
            "pkg_catalogos.pd_listar_categorias",
            with_rows=True
        )["filas"]

        mesas = db.call(
            "pkg_catalogos.pd_listar_mesas_ayuda",
            with_rows=True
        )["filas"]

        return render_template(
            "categories.html",
            categorias=categorias,
            mesas=mesas
        )

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

        return render_template(
            "categories.html",
            categorias=[],
            mesas=[]
        )


@app.post("/administracion/categorias/crear")
@admin_required
def create_category():
    user = active_user()
    nombre = request.form.get("nombre", "").strip()
    descripcion = request.form.get("descripcion", "").strip() or None

    try:
        id_mesa = int(request.form.get("id_mesa", ""))

        if not nombre:
            flash("Ingresa el nombre de la categoría.", "error")
            return redirect(url_for("categories"))

        response = db.call(
            "pkg_catalogos.pd_crear_categoria",
            [id_mesa, nombre, descripcion],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Categoría creada correctamente.", "success")
        else:
            flash("No se confirmó la creación de la categoría.", "error")

    except (ValueError, TypeError):
        flash("Selecciona una mesa de ayuda válida.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("categories"))


@app.post("/administracion/categorias/<int:id_categoria>/editar")
@admin_required
def update_category(id_categoria):
    user = active_user()
    nombre = request.form.get("nombre", "").strip()
    descripcion = request.form.get("descripcion", "").strip() or None

    if not nombre:
        flash("Ingresa el nombre de la categoría.", "error")
        return redirect(url_for("categories"))

    try:
        response = db.call(
            "pkg_catalogos.pd_actualizar_categoria",
            [id_categoria, nombre, descripcion],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Categoría actualizada correctamente.", "success")
        else:
            flash("No se confirmó la actualización de la categoría.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("categories"))


@app.post("/administracion/categorias/<int:id_categoria>/desactivar")
@admin_required
def deactivate_category(id_categoria):
    user = active_user()

    try:
        response = db.call(
            "pkg_catalogos.pd_desactivar_categoria",
            [id_categoria],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Categoría desactivada correctamente.", "success")
        else:
            flash("No se confirmó la desactivación de la categoría.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("categories"))


@app.post("/administracion/categorias/<int:id_categoria>/reactivar")
@admin_required
def reactivate_category(id_categoria):
    user = active_user()

    try:
        response = db.call(
            "pkg_catalogos.pd_reactivar_categoria",
            [id_categoria],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Categoría reactivada correctamente.", "success")
        else:
            flash("No se confirmó la reactivación de la categoría.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("categories"))


@app.post("/administracion/categorias/<int:id_categoria>/eliminar")
@admin_required
def delete_category(id_categoria):
    user = active_user()

    try:
        response = db.call(
            "pkg_catalogos.pd_eliminar_categoria",
            [id_categoria],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Categoría eliminada definitivamente.", "success")
        else:
            flash("No se confirmó la eliminación de la categoría.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("categories"))

@app.get("/administracion/usuarios")
@admin_required
def users():
    try:
        usuarios = db.call(
            "pkg_casos.pd_listar_usuarios",
            with_rows=True
        )["filas"]

        roles = db.call(
            "pkg_catalogos.pd_listar_roles",
            with_rows=True
        )["filas"]

        departamentos = db.call(
            "pkg_catalogos.pd_listar_departamentos",
            with_rows=True
        )["filas"]

        mesas = db.call(
            "pkg_catalogos.pd_listar_mesas_ayuda",
            with_rows=True
        )["filas"]

        return render_template(
            "users.html",
            usuarios=usuarios,
            roles=roles,
            departamentos=departamentos,
            mesas=mesas
        )

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

        return render_template(
            "users.html",
            usuarios=[],
            roles=[],
            departamentos=[],
            mesas=[]
        )


@app.post("/administracion/usuarios/crear")
@admin_required
def create_user():
    user = active_user()

    try:
        response = db.call(
            "pkg_casos.pd_crear_usuario",
            [
                int(request.form["id_rol"]),
                int(request.form["id_departamento"]),
                int(request.form["id_mesa"])
                if request.form.get("id_mesa") else None,
                request.form["cedula"].strip(),
                request.form["nombre"].strip(),
                request.form["primer_apellido"].strip(),
                request.form.get("segundo_apellido", "").strip() or None,
                request.form["correo"].strip(),
                request.form.get("telefono", "").strip() or None,
                request.form["password"]
            ],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Usuario creado correctamente.", "success")
        else:
            flash("No se confirmó la creación del usuario.", "error")

    except (ValueError, TypeError, KeyError):
        flash("Verifica los datos ingresados y los catálogos seleccionados.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("users"))


@app.post("/administracion/usuarios/actualizar")
@admin_required
def update_user():
    user = active_user()

    try:
        response = db.call(
            "pkg_casos.pd_actualizar_usuario",
            [
                int(request.form["id_usuario"]),
                int(request.form["id_rol"]),
                int(request.form["id_departamento"]),
                int(request.form["id_mesa"])
                if request.form.get("id_mesa") else None,
                request.form.get("telefono", "").strip() or None
            ],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Usuario actualizado correctamente.", "success")
        else:
            flash("No se confirmó la actualización del usuario.", "error")

    except (ValueError, TypeError, KeyError):
        flash("Verifica los datos seleccionados.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("users"))


@app.post("/administracion/usuarios/desactivar")
@admin_required
def deactivate_user():
    user = active_user()

    try:
        id_usuario = int(request.form["id_usuario"])

        if id_usuario == user["id_usuario"]:
            flash("No puedes desactivar tu propio usuario.", "error")
            return redirect(url_for("users"))

        response = db.call(
            "pkg_casos.pd_desactivar_usuario",
            [id_usuario],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Usuario desactivado correctamente.", "success")
        else:
            flash("No se confirmó la desactivación del usuario.", "error")

    except (ValueError, TypeError, KeyError):
        flash("Selecciona un usuario válido.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("users"))


@app.post("/administracion/usuarios/reactivar")
@admin_required
def reactivate_user():
    user = active_user()

    try:
        id_usuario = int(request.form["id_usuario"])

        response = db.call(
            "pkg_casos.pd_reactivar_usuario",
            [id_usuario],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Usuario reactivado correctamente.", "success")
        else:
            flash("No se confirmó la reactivación del usuario.", "error")

    except (ValueError, TypeError, KeyError):
        flash("Selecciona un usuario válido.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("users"))


@app.post("/administracion/usuarios/eliminar")
@admin_required
def delete_user():
    user = active_user()

    try:
        id_usuario = int(request.form["id_usuario"])

        if id_usuario == user["id_usuario"]:
            flash("No puedes eliminar tu propio usuario.", "error")
            return redirect(url_for("users"))

        response = db.call(
            "pkg_casos.pd_eliminar_usuario",
            [id_usuario],
            with_result=True,
            user_id=user["id_usuario"]
        )

        if response["resultado"] == 1:
            flash("Usuario eliminado definitivamente.", "success")
        else:
            flash("No se confirmó la eliminación del usuario.", "error")

    except (ValueError, TypeError, KeyError):
        flash("Selecciona un usuario válido.", "error")

    except Exception as exc:
        flash(db.message_from_error(exc), "error")

    return redirect(url_for("users"))


if __name__ == "__main__":

    app.run(debug=False, use_reloader=False, threaded=False)
