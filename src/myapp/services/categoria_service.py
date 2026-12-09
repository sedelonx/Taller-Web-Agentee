from myapp.extensions import db
from myapp.models import Categoria


def listar_categorias() -> list[Categoria]:
    return list(db.session.scalars(db.select(Categoria).order_by(Categoria.descripcion)).all())


def obtener_categoria(categoria_id: int) -> Categoria | None:
    return db.session.get(Categoria, categoria_id)


def crear_categoria(descripcion: str) -> Categoria:
    categoria = Categoria(descripcion=descripcion)
    db.session.add(categoria)
    db.session.commit()
    return categoria


def actualizar_categoria(categoria: Categoria, descripcion: str) -> Categoria:
    categoria.descripcion = descripcion
    db.session.commit()
    return categoria


def eliminar_categoria(categoria: Categoria) -> None:
    db.session.delete(categoria)
    db.session.commit()