from pathlib import Path
from shutil import copyfile

from flask import Flask, redirect, url_for

from myapp.config import Config
from myapp.extensions import db, server_session


def _prepare_default_database(app):
    """Crear una base local vacía a partir de la plantilla versionada."""
    if app.config["SQLALCHEMY_DATABASE_URI"] != "sqlite:///app.db":
        return

    instance_path = Path(app.instance_path)
    instance_path.mkdir(parents=True, exist_ok=True)

    database_path = instance_path / "app.db"
    template_path = instance_path / "app.default.db"

    if template_path.exists() and (
        not database_path.exists() or database_path.stat().st_size == 0
    ):
        copyfile(template_path, database_path)


def create_app(config_class=Config):
    app = Flask(__name__)

    app.config.from_object(config_class)

    _prepare_default_database(app)

    db.init_app(app)

    # Flask-Session guarda las sesiones en la misma base de datos que la app.
    app.config["SESSION_SQLALCHEMY"] = db
    server_session.init_app(app)

    from myapp.api.auth import auth_api_bp
    from myapp.api.health import health_bp
    from myapp.api.preguntas import preguntas_api_bp
    from myapp.web.auth import auth_bp
    from myapp.web.preguntas import preguntas_bp
    from myapp.web.users import users_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(auth_api_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(preguntas_api_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(preguntas_bp)

    from myapp.cli import registro_cli

    registro_cli(app)

    @app.get("/")
    def index():
        return redirect(url_for("preguntas.index"))

    return app
