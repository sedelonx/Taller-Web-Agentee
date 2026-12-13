from flask import Flask, redirect, url_for

from myapp.config import Config
from myapp.extensions import db, server_session


def create_app(config_class=Config):
    app = Flask(__name__)

    app.config.from_object(config_class)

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
