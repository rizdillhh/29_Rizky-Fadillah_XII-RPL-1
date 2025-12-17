from flask import Flask, session, request, redirect, url_for
from .config import Config
from .extensions import db, login_manager, csrf
from flask_login import current_user


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from .utils.template_helpers import get_magnitude_class, format_earthquake_time, get_earthquake_intensity, parse_coordinates, get_map_center, get_map_zoom_level, get_mmi_class, format_mmi_display, from_json
    app.jinja_env.globals.update(
        get_magnitude_class=get_magnitude_class,
        format_earthquake_time=format_earthquake_time,
        get_earthquake_intensity=get_earthquake_intensity,
        parse_coordinates=parse_coordinates,
        get_map_center=get_map_center,
        get_map_zoom_level=get_map_zoom_level,
        get_mmi_class=get_mmi_class,
        format_mmi_display=format_mmi_display,
        from_json=from_json
    )
    app.jinja_env.filters['from_json'] = from_json

    from .auth.routes import auth_bp
    from .public.routes import public_bp
    from .petugas.routes import petugas_bp
    from .admin.routes import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(public_bp)
    app.register_blueprint(petugas_bp, url_prefix="/petugas")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    
    csrf.exempt(public_bp)

    @app.after_request
    def add_cache_control_headers(response):
        if request.path.startswith('/petugas') or request.path.startswith('/admin'):
            response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, private, max-age=0'
            response.headers['Pragma'] = 'no-cache'
            response.headers['Expires'] = '0'
        return response

    with app.app_context():
        db.create_all()

    return app
