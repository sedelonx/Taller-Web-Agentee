from myapp.extensions import db
from myapp.models import Categoria, Etiqueta, Pregunta
from myapp.services.categoria_service import crear_categoria, listar_categorias

CATEGORIAS_PREDETERMINADAS = (
    "electronica",
    "mecanica",
    "cocina",
    "cultura",
    "otro",
)


def listar_preguntas() -> list[Pregunta]:
    return list(db.session.scalars(db.select(Pregunta).order_by(Pregunta.id)).all())


def obtener_pregunta(pregunta_id: int) -> Pregunta | None:
    return db.session.get(Pregunta, pregunta_id)


def listar_etiquetas() -> list[Etiqueta]:
    return list(db.session.scalars(db.select(Etiqueta).order_by(Etiqueta.descripcion)).all())


def _obtener_etiquetas_por_ids(etiqueta_ids: list[int] | None) -> list[Etiqueta]:
    if not etiqueta_ids:
        return []
    return list(db.session.scalars(db.select(Etiqueta).where(Etiqueta.id.in_(etiqueta_ids))).all())


def _nombres_normalizados(nombres: list[str] | None) -> list[str]:
    resultado: list[str] = []
    vistos: set[str] = set()
    for nombre in nombres or []:
        nombre = " ".join(nombre.split())
        if not nombre:
            continue
        clave = nombre.casefold()
        if clave in vistos:
            continue
        vistos.add(clave)
        resultado.append(nombre)
    return resultado

def _obtener_o_crear_etiqueta(nombre: str) -> Etiqueta:
    etiqueta = db.session.scalar(
        db.select(Etiqueta).where(
            db.func.lower(Etiqueta.descripcion) == nombre.lower()
        )
    )
    if etiqueta is not None:
        return etiqueta

    etiqueta = Etiqueta(descripcion=nombre)
    db.session.add(etiqueta)
    db.session.flush()
    return etiqueta


def _resolver_etiquetas(
    etiqueta_ids: list[int] | None = None,
    etiquetas: list[str] | None = None,
) -> list[Etiqueta]:
    resultado: list[Etiqueta] = []
    claves: set[str] = set()

    for etiqueta in _obtener_etiquetas_por_ids(etiqueta_ids):
        clave = etiqueta.descripcion.casefold()
        if clave not in claves:
            claves.add(clave)
            resultado.append(etiqueta)

    for nombre in _nombres_normalizados(etiquetas):
        clave = nombre.casefold()
        if clave in claves:
            continue
        claves.add(clave)
        resultado.append(_obtener_o_crear_etiqueta(nombre))

    return resultado
def obtener_o_crear_categoria(nombre_categoria: str) -> Categoria:
    nombre = nombre_categoria.strip().lower()
    if nombre not in CATEGORIAS_PREDETERMINADAS:
        nombre = "otro"

    existentes = {c.descripcion.lower(): c for c in listar_categorias()}
    if nombre in existentes:
        return existentes[nombre]

    return crear_categoria(descripcion=nombre)
def crear_pregunta(
    titulo: str,
    autor_id: int,
    categoria_nombre: str,
    etiqueta_ids: list[int] | None = None,
    etiquetas: list[str] | None = None,
) -> Pregunta:
    categoria = obtener_o_crear_categoria(categoria_nombre)
    pregunta = Pregunta(
        titulo=titulo,
        autor_id=autor_id,
        categoria_id=categoria.id,
        etiquetas=_resolver_etiquetas(etiqueta_ids, etiquetas),
    )
    db.session.add(pregunta)
    db.session.commit()
    return pregunta
def actualizar_pregunta(
    pregunta: Pregunta,
    titulo: str,
    categoria_nombre: str,
    etiqueta_ids: list[int] | None = None,
    etiquetas: list[str] | None = None,
) -> Pregunta:
    categoria = obtener_o_crear_categoria(categoria_nombre)
    pregunta.titulo = titulo
    pregunta.categoria_id = categoria.id
    if etiquetas is not None or etiqueta_ids is not None:
        pregunta.etiquetas = _resolver_etiquetas(etiqueta_ids, etiquetas)
    db.session.commit()
    return pregunta
def eliminar_pregunta(pregunta: Pregunta) -> None:
    db.session.delete(pregunta)
    db.session.commit()
