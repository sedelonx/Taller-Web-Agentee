from myapp.extensions import db


class Autor(db.Model):
    __tablename__ = "autores"

    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(50), nullable=False)

    preguntas = db.relationship("Pregunta", back_populates="autor", lazy="selectin")
    respuestas = db.relationship("RespuestaAbs", back_populates="autor", lazy="selectin")

    __mapper_args__ = {
        "polymorphic_identity": "autor",
        "polymorphic_on": tipo,
    }

    def can_ask(self) -> bool:
        return True

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self.id}>"


class Usuario(Autor):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, db.ForeignKey("autores.id"), primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    # En el diagrama figura como id: char[]; si usás un identificador externo/código
    # además de la PK numérica, podés mapearlo como codigo_usuario:
    codigo_usuario = db.Column(db.String(64), unique=True, nullable=True)

    __mapper_args__ = {
        "polymorphic_identity": "usuario",
    }

    def __repr__(self) -> str:
        return f"<Usuario id={self.id} name={self.name!r}>"


class Admin(Usuario):
    __tablename__ = "admins"

    id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), primary_key=True)

    __mapper_args__ = {
        "polymorphic_identity": "admin",
    }

    def __repr__(self) -> str:
        return f"<Admin id={self.id} name={self.name!r}>"


class Agente(Autor):
    __tablename__ = "agentes"

    id = db.Column(db.Integer, db.ForeignKey("autores.id"), primary_key=True)
    nombre = db.Column(db.String(120), nullable=True)

    __mapper_args__ = {
        "polymorphic_identity": "agente",
    }