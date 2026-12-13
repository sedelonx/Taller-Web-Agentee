import re
from urllib.parse import urljoin, urlparse

from flask import (
    Blueprint,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from myapp.extensions import db
from myapp.models import Usuario
from myapp.services.user_service import (
    autenticar,
    buscar_usuario_por_email,
    buscar_usuario_por_nombre,
    crear_usuario,
)

auth_bp = Blueprint("auth", __name__)

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Rutas accesibles sin haber iniciado sesión.
_ENDPOINTS_PUBLICOS = {
    "auth.login",
    "auth.register",
    "auth.logout",
    "auth_api.login",
    "auth_api.logout",
    "preguntas_api.index",
    "preguntas_api.detail",
    "static",
    "health.health",
}


@auth_bp.before_app_request
def cargar_usuario_actual():
    """Carga el usuario de la sesión en ``g.user`` para toda la aplicación."""
    user_id = session.get("user_id")
    g.user = db.session.get(Usuario, user_id) if user_id else None


@auth_bp.before_app_request
def exigir_autenticacion():
    """Redirige al login cuando la ruta no es pública y no hay sesión."""
    if request.endpoint in _ENDPOINTS_PUBLICOS:
        return None
    if g.get("user") is None:
        if request.path.startswith("/api/"):
            return jsonify(error="Autenticación requerida."), 401
        destino = request.full_path if request.query_string else request.path
        return redirect(url_for("auth.login", next=destino))
    return None


def _destino_seguro(target: str | None) -> str | None:
    """Devuelve ``target`` solo si apunta al mismo host (evita open redirect)."""
    if not target:
        return None
    host = urlparse(request.host_url)
    destino = urlparse(urljoin(request.host_url, target))
    if destino.scheme in {"http", "https"} and destino.netloc == host.netloc:
        return target
    return None


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if g.get("user") is not None:
        return redirect(
            _destino_seguro(request.args.get("next")) or url_for("preguntas.index")
        )

    error = None
    identificador = ""

    if request.method == "POST":
        identificador = request.form.get("identificador", "").strip()
        password = request.form.get("password", "")
        usuario = autenticar(identificador, password)

        if usuario is None:
            error = "Email, usuario o contraseña incorrectos."
        else:
            next_url = _destino_seguro(
                request.form.get("next") or request.args.get("next")
            )
            session.clear()
            session["user_id"] = usuario.id
            session.permanent = True
            return redirect(next_url or url_for("preguntas.index"))

    return (
        render_template(
            "login.html",
            error=error,
            identificador=identificador,
            next=request.form.get("next") or request.args.get("next", ""),
        ),
        401 if error else 200,
    )


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if g.get("user") is not None:
        return redirect(url_for("preguntas.index"))

    error = None
    nombre = ""
    email = ""

    if request.method == "POST":
        nombre = " ".join(request.form.get("nombre", "").split())
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        repetir = request.form.get("repetir", "")

        if not nombre:
            error = "El nombre de usuario es obligatorio."
        elif buscar_usuario_por_nombre(nombre) is not None:
            error = "El nombre de usuario ya está en uso."
        elif not email or not _EMAIL_RE.fullmatch(email):
            error = "Ingresá un email válido."
        elif buscar_usuario_por_email(email) is not None:
            error = "Ya existe una cuenta con ese email."
        elif len(password) < 6:
            error = "La contraseña debe tener al menos 6 caracteres."
        elif password != repetir:
            error = "Las contraseñas no coinciden."
        else:
            usuario = crear_usuario(
                name=nombre,
                email=email,
                password=password,
            )
            next_url = _destino_seguro(
                request.form.get("next") or request.args.get("next")
            )
            session.clear()
            session["user_id"] = usuario.id
            session.permanent = True
            return redirect(next_url or url_for("preguntas.index"))

    return (
        render_template(
            "auth/register.html",
            error=error,
            nombre=nombre,
            email=email,
            next=request.form.get("next") or request.args.get("next", ""),
        ),
        400 if error else 200,
    )


@auth_bp.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@auth_bp.route("/cuenta/password", methods=["GET", "POST"])
def cambiar_password():
    error = None
    exito = None

    if request.method == "POST":
        actual = request.form.get("actual", "")
        nueva = request.form.get("nueva", "")
        repetir = request.form.get("repetir", "")

        if not g.user.check_password(actual):
            error = "La contraseña actual no es correcta."
        elif len(nueva) < 6:
            error = "La nueva contraseña debe tener al menos 6 caracteres."
        elif nueva != repetir:
            error = "Las contraseñas nuevas no coinciden."
        else:
            g.user.set_password(nueva)
            db.session.commit()
            exito = "Contraseña actualizada correctamente."

    return (
        render_template("auth/password.html", error=error, exito=exito),
        400 if error else 200,
    )
