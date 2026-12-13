import click
from flask import Flask

from myapp.extensions import db
from myapp.services.user_service import (
    buscar_usuario_por_email,
    buscar_usuario_por_identificador,
    crear_usuario,
)


def registro_cli(app: Flask) -> None:
    @app.cli.command("crear-usuario")
    @click.argument("nombre")
    @click.option("--codigo", default=None, help="Código de usuario (único).")
    @click.option("--email", default=None, help="Email para iniciar sesión (único).")
    @click.password_option(help="Contraseña del usuario.")
    def crear_usuario_cmd(
        nombre: str,
        codigo: str | None,
        email: str | None,
        password: str,
    ) -> None:
        """Crea un usuario con contraseña para poder iniciar sesión."""
        if buscar_usuario_por_identificador(codigo or nombre) is not None:
            raise click.ClickException("Ya existe un usuario con ese nombre o código.")
        if email and buscar_usuario_por_email(email) is not None:
            raise click.ClickException("Ya existe un usuario con ese email.")
        usuario = crear_usuario(
            name=nombre,
            codigo_usuario=codigo,
            password=password,
            email=email,
        )
        click.echo(f"Usuario creado: {usuario.name} (id={usuario.id})")

    @app.cli.command("set-password")
    @click.argument("identificador")
    @click.password_option()
    def set_password_cmd(identificador: str, password: str) -> None:
        """Asigna una contraseña a un usuario existente."""
        usuario = buscar_usuario_por_identificador(identificador)
        if usuario is None:
            raise click.ClickException(f"No existe el usuario {identificador!r}.")
        usuario.set_password(password)
        db.session.commit()
        click.echo(f"Contraseña actualizada para {usuario.name}.")
