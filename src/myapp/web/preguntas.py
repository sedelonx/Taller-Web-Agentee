from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from myapp.models import TipoRta
from myapp.services.pregunta_service import (
    CATEGORIAS_PREDETERMINADAS,
    actualizar_pregunta,
    crear_pregunta,
    eliminar_pregunta,
    listar_etiquetas,
    listar_preguntas,
    obtener_pregunta,
)
from myapp.services.respuesta_service import (
    crear_respuesta,
    eliminar_respuesta,
    marcar_respuesta_aceptada,
)
from myapp.services.user_service import listar_usuarios

preguntas_bp = Blueprint("preguntas", __name__, url_prefix="/preguntas")


def _buscar_pregunta_o_404(pregunta_id: int):
    pregunta = obtener_pregunta(pregunta_id)
    if pregunta is None:
        abort(404)
    return pregunta


@preguntas_bp.get("")
@preguntas_bp.get("/")
def index():
    preguntas = listar_preguntas()
    return render_template("preguntas/index.html", preguntas=preguntas)


@preguntas_bp.get("/new")
def new():
    return render_template(
        "preguntas/new.html",
        autores=listar_usuarios(),
        categorias=CATEGORIAS_PREDETERMINADAS,
        etiquetas=listar_etiquetas(),
    )


@preguntas_bp.post("")
@preguntas_bp.post("/")
def create():
    titulo = request.form.get("titulo", "").strip()
    autor_id = request.form.get("autor_id", type=int)
    categoria = request.form.get("categoria", "").strip()
    etiqueta_ids = request.form.getlist("etiqueta_ids", type=int)

    if not titulo or not autor_id or categoria not in CATEGORIAS_PREDETERMINADAS:
        flash("Título, autor y categoría válida son obligatorios.", "info")
        return (
            render_template(
                "preguntas/new.html",
                autores=listar_usuarios(),
                categorias=CATEGORIAS_PREDETERMINADAS,
                etiquetas=listar_etiquetas(),
            ),
            400,
        )

    pregunta = crear_pregunta(
        titulo=titulo,
        autor_id=autor_id,
        categoria_nombre=categoria,
        etiqueta_ids=etiqueta_ids,
    )
    return redirect(url_for("preguntas.detail", pregunta_id=pregunta.id))


@preguntas_bp.get("/<int:pregunta_id>")
def detail(pregunta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    return render_template(
        "preguntas/detail.html",
        pregunta=pregunta,
        autores=listar_usuarios(),
        tipos_modelo=[m.value for m in TipoRta],
    )


@preguntas_bp.get("/<int:pregunta_id>/edit")
def edit(pregunta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    return render_template(
        "preguntas/edit.html",
        pregunta=pregunta,
        categorias=CATEGORIAS_PREDETERMINADAS,
        etiquetas=listar_etiquetas(),
    )


@preguntas_bp.post("/<int:pregunta_id>")
def update(pregunta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    titulo = request.form.get("titulo", "").strip()
    categoria = request.form.get("categoria", "").strip()
    etiqueta_ids = request.form.getlist("etiqueta_ids", type=int)

    if not titulo or categoria not in CATEGORIAS_PREDETERMINADAS:
        flash("Título y categoría válida son obligatorios.", "info")
        return (
            render_template(
                "preguntas/edit.html",
                pregunta=pregunta,
                categorias=CATEGORIAS_PREDETERMINADAS,
                etiquetas=listar_etiquetas(),
            ),
            400,
        )

    actualizar_pregunta(
        pregunta=pregunta,
        titulo=titulo,
        categoria_nombre=categoria,
        etiqueta_ids=etiqueta_ids,
    )
    return redirect(url_for("preguntas.detail", pregunta_id=pregunta.id))


@preguntas_bp.post("/<int:pregunta_id>/delete")
def delete(pregunta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    eliminar_pregunta(pregunta)
    return redirect(url_for("preguntas.index"))


@preguntas_bp.post("/<int:pregunta_id>/respuestas")
def add_respuesta(pregunta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    cuerpo = request.form.get("cuerpo", "").strip()
    autor_id = request.form.get("autor_id", type=int)
    subtipo = request.form.get("subtipo", "respuesta_usuario").strip()
    modelo = request.form.get("modelo", "").strip() or None

    if not cuerpo or not autor_id:
        flash("La respuesta y el autor son obligatorios.", "info")
        return redirect(url_for("preguntas.detail", pregunta_id=pregunta.id))

    crear_respuesta(
        pregunta_id=pregunta.id,
        cuerpo=cuerpo,
        autor_id=autor_id,
        subtipo=subtipo,
        modelo=modelo,
    )
    return redirect(url_for("preguntas.detail", pregunta_id=pregunta.id))


@preguntas_bp.post("/<int:pregunta_id>/respuestas/<int:respuesta_id>/accept")
def accept_respuesta(pregunta_id: int, respuesta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    marcar_respuesta_aceptada(pregunta, respuesta_id)
    return redirect(url_for("preguntas.detail", pregunta_id=pregunta.id))


@preguntas_bp.post("/<int:pregunta_id>/respuestas/<int:respuesta_id>/delete")
def delete_respuesta(pregunta_id: int, respuesta_id: int):
    _buscar_pregunta_o_404(pregunta_id)
    eliminar_respuesta(respuesta_id)
    return redirect(url_for("preguntas.detail", pregunta_id=pregunta_id))