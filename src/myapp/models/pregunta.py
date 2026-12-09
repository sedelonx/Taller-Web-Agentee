from datetime import date
from myapp.extensions import db
from myapp.models.votable import Votable

pregunta_etiqueta = db.Table(
    "pregunta_etiqueta",
    db.Column("pregunta_id", db.Integer, db.ForeignKey("preguntas.id"), primary_key=True),
    db.Column("etiqueta_id", db.Integer, db.ForeignKey("etiquetas.id"), primary_key=True),
)


class Categoria(db.Model):
    __tablename__ = "categorias"

    id = db.Column(db.Integer, primary_key=True)
    descripcion = db.Column(db.String(255), nullable=False, unique=True)

    preguntas = db.relationship("Pregunta", back_populates="categoria")

    def __repr__(self) -> str:
        return f"<Categoria {self.descripcion!r}>"


class Etiqueta(db.Model):
    __tablename__ = "etiquetas"

    id = db.Column(db.Integer, primary_key=True)
    descripcion = db.Column(db.String(100), nullable=False, unique=True)

    preguntas = db.relationship(
        "Pregunta",
        secondary=pregunta_etiqueta,
        back_populates="etiquetas",
    )

    def __repr__(self) -> str:
        return f"<Etiqueta {self.descripcion!r}>"


class Pregunta(Votable):
    __tablename__ = "preguntas"

    id = db.Column(db.Integer, db.ForeignKey("votables.id"), primary_key=True)
    titulo = db.Column(db.String(255), nullable=False)
    fecha_pub = db.Column(db.Date, nullable=False, default=date.today)

    autor_id = db.Column(db.Integer, db.ForeignKey("autores.id"), nullable=False)
    categoria_id = db.Column(db.Integer, db.ForeignKey("categorias.id"), nullable=False)
    rta_elegida_id = db.Column(
        db.Integer,
        db.ForeignKey("respuestas.id", use_alter=True, name="fk_pregunta_rta_elegida"),
        nullable=True,
    )

    autor = db.relationship("Autor", back_populates="preguntas")
    categoria = db.relationship("Categoria", back_populates="preguntas")
    etiquetas = db.relationship(
        "Etiqueta",
        secondary=pregunta_etiqueta,
        back_populates="preguntas",
    )
    respuestas = db.relationship(
        "RespuestaAbs",
        back_populates="pregunta",
        foreign_keys="RespuestaAbs.pregunta_id",
        cascade="all, delete-orphan",
    )
    rta_elegida = db.relationship(
        "RespuestaAbs",
        foreign_keys=[rta_elegida_id],
        post_update=True,
    )

    __mapper_args__ = {
        "polymorphic_identity": "pregunta",
    }

    def agregar_respuesta(self, respuesta) -> None:
        self.respuestas.append(respuesta)

    def contiene_respuesta(self) -> bool:
        return len(self.respuestas) > 0

    def dias_sin_respuesta(self) -> int:
        if not self.contiene_respuesta():
            return (date.today() - self.fecha_pub).days
        return 0

    def mostrar(self) -> str:
        return f"[{self.fecha_pub}] {self.titulo}"

    def __repr__(self) -> str:
        return f"<Pregunta id={self.id} titulo={self.titulo!r}>"