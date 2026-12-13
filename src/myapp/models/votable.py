from myapp.extensions import db


class Votable(db.Model):
    __tablename__ = "votables"

    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(50), nullable=False)

    votos = db.relationship(
        "Voto",
        back_populates="votable",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    __mapper_args__ = {
        "polymorphic_identity": "votable",
        "polymorphic_on": tipo,
    }

    @property
    def puntaje(self) -> int:
        return sum(1 if v.positivo else -1 for v in self.votos)

    def voto_de(self, usuario_id: int) -> "Voto | None":
        """Devuelve el voto del usuario para este elemento, si existe."""
        for voto in self.votos:
            if voto.usuario_id == usuario_id:
                return voto
        return None


class Voto(db.Model):
    __tablename__ = "votos"

    id = db.Column(db.Integer, primary_key=True)
    positivo = db.Column(db.Boolean, nullable=False)
    votable_id = db.Column(db.Integer, db.ForeignKey("votables.id"), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)

    votable = db.relationship("Votable", back_populates="votos")
    usuario = db.relationship("Usuario")

    __table_args__ = (
        db.UniqueConstraint(
            "votable_id",
            "usuario_id",
            name="uq_votos_votable_usuario",
        ),
    )

    def __repr__(self) -> str:
        signo = "+1" if self.positivo else "-1"
        return f"<Voto id={self.id} ({signo})>"