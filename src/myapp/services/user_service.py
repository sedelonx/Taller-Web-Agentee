from myapp.extensions import db
from myapp.models import Usuario


def listar_usuarios() -> list[Usuario]:
    return list(db.session.scalars(db.select(Usuario).order_by(Usuario.id)).all())


def obtener_usuario(user_id: int) -> Usuario | None:
    return db.session.get(Usuario, user_id)


def crear_usuario(name: str, codigo_usuario: str | None = None) -> Usuario:
    user = Usuario(name=name, codigo_usuario=codigo_usuario)
    db.session.add(user)
    db.session.commit()
    return user


def actualizar_usuario(
    user: Usuario,
    name: str,
    codigo_usuario: str | None = None,
) -> Usuario:
    user.name = name
    user.codigo_usuario = codigo_usuario
    db.session.commit()
    return user


def eliminar_usuario(user: Usuario) -> None:
    db.session.delete(user)
    db.session.commit()