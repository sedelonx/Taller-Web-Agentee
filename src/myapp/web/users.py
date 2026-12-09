from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from myapp.services.user_service import (
    actualizar_usuario,
    crear_usuario,
    eliminar_usuario,
    listar_usuarios,
    obtener_usuario,
)

users_bp = Blueprint("users", __name__, url_prefix="/users")


def _buscar_o_404(user_id: int):
    user = obtener_usuario(user_id)
    if user is None:
        abort(404)
    return user


@users_bp.get("")
@users_bp.get("/")
def index():
    users = listar_usuarios()
    return render_template("users/index.html", users=users)


@users_bp.get("/new")
def new():
    return render_template("users/new.html")


@users_bp.post("")
@users_bp.post("/")
def create():
    name = request.form.get("name", "").strip()
    codigo_usuario = request.form.get("codigo_usuario", "").strip() or None

    if not name:
        flash("El nombre es obligatorio.", "info")
        return render_template("users/new.html"), 400

    user = crear_usuario(name=name, codigo_usuario=codigo_usuario)
    return redirect(url_for("users.detail", user_id=user.id))


@users_bp.get("/<int:user_id>")
def detail(user_id: int):
    user = _buscar_o_404(user_id)
    return render_template("users/detail.html", user=user)


@users_bp.get("/<int:user_id>/edit")
def edit(user_id: int):
    user = _buscar_o_404(user_id)
    return render_template("users/edit.html", user=user)


@users_bp.post("/<int:user_id>")
def update(user_id: int):
    user = _buscar_o_404(user_id)
    name = request.form.get("name", "").strip()
    codigo_usuario = request.form.get("codigo_usuario", "").strip() or None

    if not name:
        flash("El nombre es obligatorio.", "info")
        return render_template("users/edit.html", user=user), 400

    actualizar_usuario(user=user, name=name, codigo_usuario=codigo_usuario)
    return redirect(url_for("users.detail", user_id=user.id))


@users_bp.post("/<int:user_id>/delete")
def delete(user_id: int):
    user = _buscar_o_404(user_id)
    eliminar_usuario(user)
    return redirect(url_for("users.index"))