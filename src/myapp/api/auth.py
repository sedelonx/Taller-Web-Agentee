from flask import Blueprint, g, jsonify, request, session

from myapp.services.user_service import autenticar

auth_api_bp = Blueprint("auth_api", __name__, url_prefix="/api")


def _serializar_usuario(usuario) -> dict:
    return {
        "id": usuario.id,
        "nombre": usuario.name,
        "email": usuario.email,
        "codigo": usuario.codigo_usuario,
    }


@auth_api_bp.post("/login")
def login():
    """Inicia sesión vía API y deja la cookie de sesión para el resto de llamadas."""
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return jsonify(error="El cuerpo debe ser un objeto JSON."), 400

    identificador = (
        datos.get("identificador")
        or datos.get("email")
        or datos.get("usuario")
    )
    password = datos.get("password")

    if not isinstance(identificador, str) or not identificador.strip():
        return jsonify(error="Falta el campo 'identificador'."), 400
    if not isinstance(password, str) or not password:
        return jsonify(error="Falta el campo 'password'."), 400

    usuario = autenticar(identificador, password)
    if usuario is None:
        return jsonify(error="Email, usuario o contraseña incorrectos."), 401

    session.clear()
    session["user_id"] = usuario.id
    session.permanent = True
    return jsonify(usuario=_serializar_usuario(usuario))


@auth_api_bp.get("/me")
def me():
    """Devuelve el usuario de la sesión actual."""
    return jsonify(usuario=_serializar_usuario(g.user))


@auth_api_bp.post("/logout")
def logout():
    """Cierra la sesión actual."""
    session.clear()
    return "", 204
