from myapp.extensions import db

class Etiqueta(db.Model):
    __tablename__ = "etiqueta"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False, unique=True)