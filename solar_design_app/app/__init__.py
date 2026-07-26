from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    # --- Import all blueprints ---
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.project import project_bp          # defined as project_bp in project.py
    from app.routes.house_load import house_load_bp
    from app.routes.solar_resource import solar_resource_bp
    from app.routes.panel_selection import panel_selection_bp
    from app.routes.battery_selection import battery_selection_bp   # defined as battery_selection_bp
    from app.routes.inverter_selection import inverter_selection_bp
    from app.routes.charge_controller import charge_controller_bp
    from app.routes.cable_sizing import cable_sizing_bp
    from app.routes.protective_devices import protective_devices_bp
    from app.routes.wiring_diagram import wiring_diagram_bp
    from app.routes.sld import sld_bp
    from app.routes.bom import bom_bp
    from app.routes.report import report_bp

    # --- Register blueprints ---
    # Auth and dashboard at root
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/')

    # Project management – routes are defined under '/project' prefix
    app.register_blueprint(project_bp, url_prefix='/project')

    # All other blueprints already include the full path in their definition,
    # so we register them without an extra prefix.
    # For example, house_load_bp has url_prefix='/project/<int:project_id>/load'
    app.register_blueprint(house_load_bp)
    app.register_blueprint(solar_resource_bp)
    app.register_blueprint(panel_selection_bp)
    app.register_blueprint(battery_selection_bp)
    app.register_blueprint(inverter_selection_bp)
    app.register_blueprint(charge_controller_bp)
    app.register_blueprint(cable_sizing_bp)
    app.register_blueprint(protective_devices_bp)
    app.register_blueprint(wiring_diagram_bp)
    app.register_blueprint(sld_bp)
    app.register_blueprint(bom_bp)
    app.register_blueprint(report_bp)

    return app