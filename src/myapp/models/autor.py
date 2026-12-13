from werkzeug.security import check_password_hash, generate_password_hash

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
    email = db.Column(db.String(255), nullable=True)
    # En el diagrama figura como id: char[]; si usás un identificador externo/código
    # además de la PK numérica, podés mapearlo como codigo_usuario:
    codigo_usuario = db.Column(db.String(64), unique=True, nullable=True)
    password_hash = db.Column(db.String(255), nullable=True)

    __table_args__ = (
        db.Index("uq_usuarios_email", "email", unique=True),
    )

    __mapper_args__ = {
        "polymorphic_identity": "usuario",
    }

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        if not self.password_hash:
            return False
        return check_password_hash(self.password_hash, password)

    @property
    def has_password(self) -> bool:
        return bool(self.password_hash)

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