import enum
from datetime import date
from myapp.extensions import db
from myapp.models.votable import Votable


class TipoRta(enum.Enum):
    USUARIO = "USUARIO"
    GEMINI = "GEMINI"
    CHAT_GPT = "CHAT_GPT"
    CLAUDE = "CLAUDE"
    AGENTE = "AGENTE"


class RespuestaAbs(Votable):
    __tablename__ = "respuestas"

    id = db.Column(db.Integer, db.ForeignKey("votables.id"), primary_key=True)
    fecha_pub = db.Column(db.Date, nullable=False, default=date.today)
    accepted = db.Column(db.Boolean, nullable=False, default=False)
    cuerpo = db.Column(db.Text, nullable=False)
    subtipo = db.Column(db.String(50), nullable=False)

    autor_id = db.Column(db.Integer, db.ForeignKey("autores.id"), nullable=False)
    pregunta_id = db.Column(db.Integer, db.ForeignKey("preguntas.id"), nullable=False)

    autor = db.relationship("Autor", back_populates="respuestas")
    pregunta = db.relationship(
        "Pregunta",
        back_populates="respuestas",
        foreign_keys=[pregunta_id],
    )

    __mapper_args__ = {
        "polymorphic_identity": "respuesta_abs",
        "polymorphic_on": subtipo,
    }

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self.id}>"


class RespuestaUsuario(RespuestaAbs):
    __tablename__ = "respuestas_usuario"

    id = db.Column(db.Integer, db.ForeignKey("respuestas.id"), primary_key=True)

    __mapper_args__ = {
        "polymorphic_identity": "respuesta_usuario",
    }


class RespuestaAgente(RespuestaAbs):
    __tablename__ = "respuestas_agente"

    id = db.Column(db.Integer, db.ForeignKey("respuestas.id"), primary_key=True)

    __mapper_args__ = {
        "polymorphic_identity": "respuesta_agente",
    }


class RespuestaGenerada(RespuestaAbs):
    __tablename__ = "respuestas_generada"

    id = db.Column(db.Integer, db.ForeignKey("respuestas.id"), primary_key=True)
    modelo = db.Column(db.Enum(TipoRta), nullable=True)

    __mapper_args__ = {
        "polymorphic_identity": "respuesta_generada",
    }