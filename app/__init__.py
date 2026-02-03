"""
Modern Grocy Flask Application
"""
from flask import Flask
from dotenv import load_dotenv
import os
from datetime import timedelta


def create_app():
    """Application factory for Modern Grocy"""
    # Load environment variables
    load_dotenv()
    
    app = Flask(__name__, 
                template_folder='../templates',
                static_folder='../static')
    
    # Load configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['GROCY_URL'] = os.getenv('GROCY_URL', 'http://localhost:9283')
    app.config['GROCY_API_KEY'] = os.getenv('GROCY_API_KEY', '')
    
    # Session configuration
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
    app.config['SESSION_COOKIE_SECURE'] = False  # Set to True in production with HTTPS
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    
    # Register blueprints
    from app.routes import main_bp
    app.register_blueprint(main_bp)
    
    return app
