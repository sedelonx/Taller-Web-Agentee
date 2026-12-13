import re

from flask import (
    Blueprint,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)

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
    obtener_respuesta,
    respuestas_ordenadas,
)
from myapp.services.voto_service import votar as registrar_voto

preguntas_bp = Blueprint("preguntas", __name__, url_prefix="/preguntas")


def _buscar_pregunta_o_404(pregunta_id: int):
    pregunta = obtener_pregunta(pregunta_id)
    if pregunta is None:
        abort(404)
    return pregunta


def _exigir_autor(pregunta) -> None:
    """Solo el autor de la pregunta puede modificarla."""
    if pregunta.autor_id != g.user.id:
        abort(403)


def _parsear_etiquetas(texto: str) -> list[str]:
    return [parte.strip() for parte in re.split(r"[,\n;]+", texto) if parte.strip()]


def _redireccion_segura(destino: str | None) -> str | None:
    if destino and destino.startswith("/") and not destino.startswith("//"):
        return destino
    return None


@preguntas_bp.get("")
@preguntas_bp.get("/")
def index():
    preguntas = listar_preguntas()
    return render_template("preguntas/index.html", preguntas=preguntas)


@preguntas_bp.get("/new")
def new():
    return render_template(
        "preguntas/new.html",
        categorias=CATEGORIAS_PREDETERMINADAS,
        etiquetas=listar_etiquetas(),
    )


@preguntas_bp.post("")
@preguntas_bp.post("/")
def create():
    titulo = request.form.get("titulo", "").strip()
    categoria = request.form.get("categoria", "").strip()
    etiquetas = _parsear_etiquetas(request.form.get("etiquetas", ""))

    if not titulo or categoria not in CATEGORIAS_PREDETERMINADAS:
        flash("Título y categoría válida son obligatorios.", "info")
        return (
            render_template(
                "preguntas/new.html",
                categorias=CATEGORIAS_PREDETERMINADAS,
                etiquetas=listar_etiquetas(),
            ),
            400,
        )

    pregunta = crear_pregunta(
        titulo=titulo,
        autor_id=g.user.id,
        categoria_nombre=categoria,
        etiquetas=etiquetas,
    )
    return redirect(url_for("preguntas.detail", pregunta_id=pregunta.id))


@preguntas_bp.get("/<int:pregunta_id>")
def detail(pregunta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    return render_template(
        "preguntas/detail.html",
        pregunta=pregunta,
        respuestas=respuestas_ordenadas(pregunta),
    )


@preguntas_bp.get("/<int:pregunta_id>/edit")
def edit(pregunta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    _exigir_autor(pregunta)
    return render_template(
        "preguntas/edit.html",
        pregunta=pregunta,
        categorias=CATEGORIAS_PREDETERMINADAS,
        etiquetas=listar_etiquetas(),
    )


@preguntas_bp.post("/<int:pregunta_id>")
def update(pregunta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    _exigir_autor(pregunta)

    titulo = request.form.get("titulo", "").strip()
    categoria = request.form.get("categoria", "").strip()
    etiquetas = _parsear_etiquetas(request.form.get("etiquetas", ""))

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
        etiquetas=etiquetas,
    )
    return redirect(url_for("preguntas.detail", pregunta_id=pregunta.id))


@preguntas_bp.post("/<int:pregunta_id>/delete")
def delete(pregunta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    _exigir_autor(pregunta)
    eliminar_pregunta(pregunta)
    return redirect(url_for("preguntas.index"))


@preguntas_bp.post("/<int:pregunta_id>/votos/<string:sentido>")
def votar(pregunta_id: int, sentido: str):
    if sentido not in {"positivo", "negativo"}:
        abort(404)

    pregunta = _buscar_pregunta_o_404(pregunta_id)
    registrar_voto(
        votable_id=pregunta.id,
        usuario_id=g.user.id,
        positivo=sentido == "positivo",
    )

    destino = _redireccion_segura(request.form.get("next"))
    return redirect(destino or url_for("preguntas.index"))


@preguntas_bp.post("/<int:pregunta_id>/respuestas")
def add_respuesta(pregunta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    cuerpo = request.form.get("cuerpo", "").strip()

    if not cuerpo:
        flash("La respuesta es obligatoria.", "info")
        return redirect(url_for("preguntas.detail", pregunta_id=pregunta.id))

    crear_respuesta(
        pregunta_id=pregunta.id,
        cuerpo=cuerpo,
        autor_id=g.user.id,
    )
    return redirect(url_for("preguntas.detail", pregunta_id=pregunta.id))


@preguntas_bp.post(
    "/<int:pregunta_id>/respuestas/<int:respuesta_id>/votos/<string:sentido>"
)
def votar_respuesta(pregunta_id: int, respuesta_id: int, sentido: str):
    if sentido not in {"positivo", "negativo"}:
        abort(404)

    pregunta = _buscar_pregunta_o_404(pregunta_id)
    respuesta = obtener_respuesta(respuesta_id)
    if respuesta is None or respuesta.pregunta_id != pregunta.id:
        abort(404)

    registrar_voto(
        votable_id=respuesta.id,
        usuario_id=g.user.id,
        positivo=sentido == "positivo",
    )

    destino = _redireccion_segura(request.form.get("next"))
    return redirect(destino or url_for("preguntas.detail", pregunta_id=pregunta.id))


@preguntas_bp.post("/<int:pregunta_id>/respuestas/<int:respuesta_id>/accept")
def accept_respuesta(pregunta_id: int, respuesta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    _exigir_autor(pregunta)
    marcar_respuesta_aceptada(pregunta, respuesta_id)
    return redirect(url_for("preguntas.detail", pregunta_id=pregunta.id))


@preguntas_bp.post("/<int:pregunta_id>/respuestas/<int:respuesta_id>/delete")
def delete_respuesta(pregunta_id: int, respuesta_id: int):
    pregunta = _buscar_pregunta_o_404(pregunta_id)
    respuesta = obtener_respuesta(respuesta_id)

    if respuesta is None or respuesta.pregunta_id != pregunta.id:
        abort(404)

    if respuesta.autor_id != g.user.id and pregunta.autor_id != g.user.id:
        abort(403)

    eliminar_respuesta(respuesta_id)
    return redirect(url_for("preguntas.detail", pregunta_id=pregunta_id))
