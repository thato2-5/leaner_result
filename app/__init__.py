# app/__init__.py
from flask import Flask
from config import config
from .extensions import db, login_manager, migrate, bootstrap, moment

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    
    # Setup login manager
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    # Import and register the user loader after db is initialized
    from .login import load_user
    
    migrate.init_app(app, db)
    bootstrap.init_app(app)
    moment.init_app(app)
    
    # Register blueprints
    from .auth.routes import auth
    app.register_blueprint(auth, url_prefix='/auth')
    
    from .main.routes import main
    app.register_blueprint(main)
    
    from .results.routes import results
    app.register_blueprint(results, url_prefix='/results')
    
    return app
