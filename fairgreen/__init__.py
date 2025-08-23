"""Fairgreen Service Management System Flask Application Factory."""

import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, render_template
from .config import config
from .extensions import db, migrate, login_manager, csrf, jwt, limiter
from flask_wtf.csrf import generate_csrf


def create_app(config_name=None):
    """Create Flask application instance."""
    
    if config_name is None:
        config_name = os.environ.get('FLASK_CONFIG', 'development')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    jwt.init_app(app)
    limiter.init_app(app)
    
    # Import models to register them
    from . import models
    
    # Register blueprints
    from .auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    from .service import bp as service_bp
    app.register_blueprint(service_bp, url_prefix='/service')
    
    from .inventory import bp as inventory_bp
    app.register_blueprint(inventory_bp, url_prefix='/inventory')
    
    from .api import bp as api_bp
    app.register_blueprint(api_bp, url_prefix='/api/v1')
    
    # Exempt API routes from CSRF protection
    csrf.exempt(api_bp)
    
    from .admin import bp as admin_bp
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Register main routes
    @app.route('/')
    def index():
        """Home page."""
        return render_template('base/index.html')
    
    @app.route('/about')
    def about():
        """About page."""
        return render_template('base/about.html')
    
    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('base/404.html'), 404
    
    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('base/403.html'), 403
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('base/500.html'), 500
    
    # CLI commands
    @app.cli.command()
    def init_db():
        """Initialize the database."""
        db.create_all()
        
        # Create default service categories
        from .models import create_default_categories
        create_default_categories()
        
        print("Database initialized successfully!")
    
    @app.cli.command()
    def create_admin():
        """Create admin user."""
        from .models import User, UserRole
        
        admin = User.query.filter_by(email='admin@fairgreenlimited.com').first()
        if admin:
            print("Admin user already exists!")
            return
        
        admin = User(
            name='System Administrator',
            email='admin@fairgreenlimited.com',
            phone='+233 302 904 649',
            role=UserRole.ADMIN
        )
        admin.set_password('admin123')  # Change this in production
        
        db.session.add(admin)
        db.session.commit()
        
        print("Admin user created successfully!")
        print("Email: admin@fairgreenlimited.com")
        print("Password: admin123")
    
    # Context processors
    @app.context_processor
    def inject_company_info():
        """Inject company information into templates."""
        return {
            'COMPANY_NAME': app.config.get('COMPANY_NAME'),
            'COMPANY_PHONE': app.config.get('COMPANY_PHONE'),
            'COMPANY_EMAIL': app.config.get('COMPANY_EMAIL'),
        }
    
    @app.context_processor
    def inject_csrf_token():
        """Inject CSRF token function into templates."""
        return dict(csrf_token=generate_csrf)
    
    # Configure logging for production
    if not app.debug and not app.testing:
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        file_handler = RotatingFileHandler(
            'logs/fairgreen.log', 
            maxBytes=10240000, 
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s '
            '[in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        
        app.logger.setLevel(logging.INFO)
        app.logger.info('Fairgreen Service Management startup')
    
    return app
