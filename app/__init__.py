"""
app/__init__.py — Application factory.
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from config import active_config

db           = SQLAlchemy()
login_manager = LoginManager()
bcrypt        = Bcrypt()


def create_app(config_class=active_config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Extensions
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)

    login_manager.login_view      = "auth.login"
    login_manager.login_message   = "Please log in to access this page."
    login_manager.login_message_category = "info"

    # Blueprints
    from app.routes.auth   import auth_bp
    from app.routes.main   import main_bp
    from app.routes.upload import upload_bp

    app.register_blueprint(auth_bp,   url_prefix="/auth")
    app.register_blueprint(main_bp,   url_prefix="/")
    app.register_blueprint(upload_bp, url_prefix="/files")

    # Create tables
    with app.app_context():
        db.create_all()

    return app
