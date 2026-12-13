from myapp.extensions import db
from myapp.models import (
    Pregunta,
    RespuestaAbs,
    RespuestaAgente,
    RespuestaGenerada,
    RespuestaUsuario,
    TipoRta,
)

_SUBCLASES_POR_TIPO = {
    "respuesta_usuario": RespuestaUsuario,
    "respuesta_agente": RespuestaAgente,
    "respuesta_generada": RespuestaGenerada,
}


def crear_respuesta(
    pregunta_id: int,
    cuerpo: str,
    autor_id: int,
    subtipo: str = "respuesta_usuario",
    modelo: TipoRta | str | None = None,
) -> RespuestaAbs:
    clase = _SUBCLASES_POR_TIPO.get(subtipo, RespuestaUsuario)
    kwargs = {
        "pregunta_id": pregunta_id,
        "cuerpo": cuerpo,
        "autor_id": autor_id,
        # ``RespuestaAbs`` redefine el discriminador polimórfico a ``subtipo``,
        # por lo que hay que completar a mano el ``tipo`` de la tabla base.
        "tipo": "respuesta_abs",
    }

    if clase is RespuestaGenerada and modelo:
        kwargs["modelo"] = modelo if isinstance(modelo, TipoRta) else TipoRta(modelo)

    respuesta = clase(**kwargs)
    db.session.add(respuesta)
    db.session.commit()
    return respuesta


def eliminar_respuesta(respuesta_id: int) -> None:
    respuesta = db.session.get(RespuestaAbs, respuesta_id)
    if respuesta is None:
        return

    pregunta = respuesta.pregunta
    if pregunta is not None and pregunta.rta_elegida_id == respuesta.id:
        pregunta.rta_elegida_id = None

    db.session.delete(respuesta)
    db.session.commit()


def respuestas_ordenadas(pregunta: Pregunta) -> list[RespuestaAbs]:
    """Devuelve las respuestas con la elegida primero y luego por id."""
    elegida_id = pregunta.rta_elegida_id

    def clave(respuesta: RespuestaAbs) -> tuple[int, int]:
        es_elegida = respuesta.accepted or respuesta.id == elegida_id
        return (0 if es_elegida else 1, respuesta.id)

    return sorted(pregunta.respuestas, key=clave)


def obtener_respuesta(respuesta_id: int) -> RespuestaAbs | None:
    return db.session.get(RespuestaAbs, respuesta_id)


def marcar_respuesta_aceptada(pregunta: Pregunta, respuesta_id: int) -> None:
    respuesta = db.session.get(RespuestaAbs, respuesta_id)
    if respuesta is None or respuesta.pregunta_id != pregunta.id:
        return

    for r in pregunta.respuestas:
        r.accepted = r.id == respuesta.id

    pregunta.rta_elegida_id = respuesta.id
    db.session.commit()