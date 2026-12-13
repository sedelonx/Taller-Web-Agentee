from flask import Blueprint, g, jsonify, request

from myapp.services.pregunta_service import (
    CATEGORIAS_PREDETERMINADAS,
    actualizar_pregunta,
    crear_pregunta,
    eliminar_pregunta,
    listar_preguntas,
    obtener_pregunta,
)
from myapp.services.respuesta_service import respuestas_ordenadas

preguntas_api_bp = Blueprint(
    "preguntas_api",
    __name__,
    url_prefix="/api/preguntas",
)


def _error(mensaje: str, status: int = 400):
    return jsonify(error=mensaje), status


def _nombre_autor(autor) -> str | None:
    if autor is None:
        return None
    return getattr(autor, "name", None) or getattr(autor, "nombre", None)


def _serializar_autor(autor) -> dict | None:
    if autor is None:
        return None
    return {
        "id": autor.id,
        "tipo": getattr(autor, "tipo", None),
        "nombre": _nombre_autor(autor),
    }


def _serializar_respuesta(respuesta, elegida: bool = False) -> dict:
    modelo = getattr(respuesta, "modelo", None)
    return {
        "id": respuesta.id,
        "cuerpo": respuesta.cuerpo,
        "tipo": respuesta.subtipo,
        "accepted": respuesta.accepted,
        "elegida": elegida,
        "puntaje": respuesta.puntaje,
        "modelo": modelo.value if modelo is not None else None,
        "autor": _serializar_autor(respuesta.autor),
    }


def _serializar_pregunta(
    pregunta,
    incluir_respuestas: bool = False,
) -> dict:
    datos = {
        "id": pregunta.id,
        "titulo": pregunta.titulo,
        "fecha_pub": pregunta.fecha_pub.isoformat(),
        "categoria": (
            pregunta.categoria.descripcion if pregunta.categoria else None
        ),
        "autor": _serializar_autor(pregunta.autor),
        "etiquetas": [etiqueta.descripcion for etiqueta in pregunta.etiquetas],
        "puntaje": pregunta.puntaje,
        "cantidad_respuestas": len(pregunta.respuestas),
    }

    if incluir_respuestas:
        datos["respuestas"] = [
            _serializar_respuesta(
                respuesta,
                elegida=(
                    respuesta.accepted
                    or respuesta.id == pregunta.rta_elegida_id
                ),
            )
            for respuesta in respuestas_ordenadas(pregunta)
        ]

    return datos


def _validar_etiquetas(valor) -> list[str] | None:
    if not isinstance(valor, list):
        return None
    if not all(isinstance(etiqueta, str) for etiqueta in valor):
        return None
    return [etiqueta.strip() for etiqueta in valor if etiqueta.strip()]


def _buscar_pregunta(pregunta_id: int):
    pregunta = obtener_pregunta(pregunta_id)
    if pregunta is None:
        return None, _error("Pregunta no encontrada.", 404)
    return pregunta, None


@preguntas_api_bp.get("")
@preguntas_api_bp.get("/")
def index():
    return jsonify(
        [_serializar_pregunta(pregunta) for pregunta in listar_preguntas()]
    )


@preguntas_api_bp.get("/<int:pregunta_id>")
def detail(pregunta_id: int):
    pregunta, error = _buscar_pregunta(pregunta_id)
    if error is not None:
        return error
    return jsonify(_serializar_pregunta(pregunta, incluir_respuestas=True))


@preguntas_api_bp.post("")
@preguntas_api_bp.post("/")
def create():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return _error("El cuerpo debe ser un objeto JSON.")

    titulo = datos.get("titulo")
    categoria = datos.get("categoria")
    etiquetas = datos.get("etiquetas", [])

    if not isinstance(titulo, str) or not titulo.strip():
        return _error("El campo 'titulo' es obligatorio.")

    if (
        not isinstance(categoria, str)
        or categoria.strip() not in CATEGORIAS_PREDETERMINADAS
    ):
        return _error(
            "El campo 'categoria' debe ser una de: "
            + ", ".join(CATEGORIAS_PREDETERMINADAS)
            + "."
        )

    etiquetas = _validar_etiquetas(etiquetas)
    if etiquetas is None:
        return _error("'etiquetas' debe ser una lista de strings.")

    pregunta = crear_pregunta(
        titulo=titulo.strip(),
        autor_id=g.user.id,
        categoria_nombre=categoria.strip(),
        etiquetas=etiquetas,
    )
    return jsonify(_serializar_pregunta(pregunta, incluir_respuestas=True)), 201


@preguntas_api_bp.patch("/<int:pregunta_id>")
def update(pregunta_id: int):
    pregunta, error = _buscar_pregunta(pregunta_id)
    if error is not None:
        return error

    if pregunta.autor_id != g.user.id:
        return _error("Solo el autor puede modificar esta pregunta.", 403)

    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return _error("El cuerpo debe ser un objeto JSON.")
    if not datos:
        return _error("No hay campos para actualizar.")

    titulo = pregunta.titulo
    if "titulo" in datos:
        if not isinstance(datos["titulo"], str) or not datos["titulo"].strip():
            return _error("'titulo' no puede estar vacío.")
        titulo = datos["titulo"].strip()

    categoria = (
        pregunta.categoria.descripcion if pregunta.categoria else "otro"
    )
    if "categoria" in datos:
        if (
            not isinstance(datos["categoria"], str)
            or datos["categoria"].strip() not in CATEGORIAS_PREDETERMINADAS
        ):
            return _error(
                "El campo 'categoria' debe ser una de: "
                + ", ".join(CATEGORIAS_PREDETERMINADAS)
                + "."
            )
        categoria = datos["categoria"].strip()

    etiquetas = None
    if "etiquetas" in datos:
        etiquetas = _validar_etiquetas(datos["etiquetas"])
        if etiquetas is None:
            return _error("'etiquetas' debe ser una lista de strings.")

    actualizar_pregunta(
        pregunta=pregunta,
        titulo=titulo,
        categoria_nombre=categoria,
        etiquetas=etiquetas,
    )
    return jsonify(_serializar_pregunta(pregunta, incluir_respuestas=True))


@preguntas_api_bp.delete("/<int:pregunta_id>")
def delete(pregunta_id: int):
    pregunta, error = _buscar_pregunta(pregunta_id)
    if error is not None:
        return error

    if pregunta.autor_id != g.user.id:
        return _error("Solo el autor puede eliminar esta pregunta.", 403)

    eliminar_pregunta(pregunta)
    return "", 204
