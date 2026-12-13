from myapp.extensions import db
from myapp.models import Usuario


def listar_usuarios() -> list[Usuario]:
    return list(db.session.scalars(db.select(Usuario).order_by(Usuario.id)).all())


def obtener_usuario(user_id: int) -> Usuario | None:
    return db.session.get(Usuario, user_id)


def buscar_usuario_por_nombre(nombre: str) -> Usuario | None:
    return db.session.scalar(
        db.select(Usuario)
        .where(db.func.lower(Usuario.name) == nombre.strip().lower())
        .order_by(Usuario.id)
        .limit(1)
    )


def buscar_usuario_por_email(email: str | None) -> Usuario | None:
    if not email:
        return None
    return db.session.scalar(
        db.select(Usuario)
        .where(db.func.lower(Usuario.email) == email.strip().lower())
        .order_by(Usuario.id)
        .limit(1)
    )


def buscar_usuario_por_identificador(identificador: str) -> Usuario | None:
    """Busca por email, nombre o código de usuario."""
    identificador = identificador.strip()
    if not identificador:
        return None

    if "@" in identificador:
        return buscar_usuario_por_email(identificador)

    usuario = buscar_usuario_por_nombre(identificador)
    if usuario is not None:
        return usuario

    return db.session.scalar(
        db.select(Usuario).where(Usuario.codigo_usuario == identificador)
    )


def autenticar(identificador: str, password: str) -> Usuario | None:
    usuario = buscar_usuario_por_identificador(identificador)
    if usuario is None or not usuario.check_password(password):
        return None
    return usuario


def crear_usuario(
    name: str,
    codigo_usuario: str | None = None,
    password: str | None = None,
    email: str | None = None,
) -> Usuario:
    email = email.strip().lower() if email else None
    user = Usuario(name=name, codigo_usuario=codigo_usuario, email=email)
    if password:
        user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


def actualizar_usuario(
    user: Usuario,
    name: str,
    codigo_usuario: str | None = None,
    password: str | None = None,
    email: str | None = None,
) -> Usuario:
    user.name = name
    user.codigo_usuario = codigo_usuario
    user.email = email.strip().lower() if email else None
    if password:
        user.set_password(password)
    db.session.commit()
    return user


def eliminar_usuario(user: Usuario) -> None:
    db.session.delete(user)
    db.session.commit()
