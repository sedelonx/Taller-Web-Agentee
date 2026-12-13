from myapp.extensions import db
from myapp.models import Voto


def votar(votable_id: int, usuario_id: int, positivo: bool) -> Voto | None:
    """Registra, cambia o quita el voto de un usuario sobre un votable.

    Si el usuario ya había votado en el mismo sentido, el voto se elimina
    (funciona como toggle). Si había votado en sentido contrario, se actualiza.
    """
    voto = db.session.scalar(
        db.select(Voto).where(
            Voto.votable_id == votable_id,
            Voto.usuario_id == usuario_id,
        )
    )

    if voto is None:
        voto = Voto(
            votable_id=votable_id,
            usuario_id=usuario_id,
            positivo=positivo,
        )
        db.session.add(voto)
    elif voto.positivo == positivo:
        db.session.delete(voto)
        voto = None
    else:
        voto.positivo = positivo

    db.session.commit()
    return voto
