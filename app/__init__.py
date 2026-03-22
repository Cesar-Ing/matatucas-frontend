from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import configuracion

# Inicialización de extensiones
bd = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = "Por favor inicia sesión para acceder a esta página."

def crear_app(nombre_config='por_defecto'):
    app = Flask(__name__)
    app.config.from_object(configuracion[nombre_config])

    # Inicializar extensiones
    bd.init_app(app)
    login_manager.init_app(app)

    # Registro de Blueprints
    from .auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')

    from .main import main as main_blueprint
    app.register_blueprint(main_blueprint)

    from .cursos import cursos as cursos_blueprint
    app.register_blueprint(cursos_blueprint, url_prefix='/cursos')

    from .admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint, url_prefix='/admin')

    return app

# Cargador de usuario para Flask-Login
from .modelos import Usuario

@login_manager.user_loader
def cargar_usuario(user_id):
    return Usuario.query.get(int(user_id))
