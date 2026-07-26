from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from app import db, login_manager

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120))
    password_hash = db.Column(db.String(128))
    full_name = db.Column(db.String(100))
    company = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    projects = db.relationship('Project', backref='user', lazy=True)

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100))
    project_type = db.Column(db.String(20))
    date = db.Column(db.Date, default=date.today)
    description = db.Column(db.Text)

    # System parameters
    peak_sun_hours = db.Column(db.Float, default=5.0)
    ambient_temp = db.Column(db.Float, default=25.0)
    system_loss = db.Column(db.Float, default=15.0)
    panel_tilt = db.Column(db.Float, default=30.0)
    backup_days = db.Column(db.Integer, default=1)
    system_voltage = db.Column(db.Integer, default=48)

    # Cached results
    daily_consumption_kwh = db.Column(db.Float)
    night_consumption_kwh = db.Column(db.Float)
    day_consumption_kwh = db.Column(db.Float)

    # Selected equipment
    selected_panel_id = db.Column(db.Integer, db.ForeignKey('solar_panel.id'))
    selected_battery_id = db.Column(db.Integer, db.ForeignKey('battery.id'))
    selected_inverter_id = db.Column(db.Integer, db.ForeignKey('inverter.id'))
    selected_controller_id = db.Column(db.Integer, db.ForeignKey('charge_controller.id'))

    # Relationships
    rooms = db.relationship('Room', backref='project', lazy=True, cascade='all, delete-orphan')
    appliances = db.relationship('Appliance', backref='project', lazy=True, cascade='all, delete-orphan')
    load_calc = db.relationship('LoadCalculation', backref='project', uselist=False)

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    name = db.Column(db.String(50), nullable=False)

class Appliance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('room.id'))
    name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    power_watts = db.Column(db.Float, nullable=False)
    surge_watts = db.Column(db.Float, default=0)
    hours_day = db.Column(db.Float, default=0)
    hours_night = db.Column(db.Float, default=0)
    priority = db.Column(db.String(20), default='Non-Essential')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # ⬇️ ADD THIS RELATIONSHIP ⬇️
    room = db.relationship('Room', backref='appliances')

class LoadCalculation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    total_connected_load = db.Column(db.Float)
    running_load = db.Column(db.Float)
    peak_load = db.Column(db.Float)
    day_energy_kwh = db.Column(db.Float)
    night_energy_kwh = db.Column(db.Float)
    total_energy_kwh = db.Column(db.Float)
    weekly_kwh = db.Column(db.Float)
    monthly_kwh = db.Column(db.Float)
    annual_kwh = db.Column(db.Float)
    calculated_at = db.Column(db.DateTime)

class SolarPanel(db.Model):
    __tablename__ = 'solar_panel'
    id = db.Column(db.Integer, primary_key=True)
    manufacturer = db.Column(db.String(50))
    model = db.Column(db.String(50))
    rated_power = db.Column(db.Float)
    voc = db.Column(db.Float)
    vmp = db.Column(db.Float)
    isc = db.Column(db.Float)
    imp = db.Column(db.Float)
    efficiency = db.Column(db.Float)
    dimensions = db.Column(db.String(50))
    weight = db.Column(db.Float)
    cell_type = db.Column(db.String(20))
    temp_coeff = db.Column(db.Float)

class Battery(db.Model):
    __tablename__ = 'battery'
    id = db.Column(db.Integer, primary_key=True)
    manufacturer = db.Column(db.String(50))
    model = db.Column(db.String(50))
    voltage = db.Column(db.Float)
    capacity_ah = db.Column(db.Float)
    energy_kwh = db.Column(db.Float)
    chemistry = db.Column(db.String(20))
    max_charge_current = db.Column(db.Float)
    max_discharge_current = db.Column(db.Float)
    dod = db.Column(db.Float)
    efficiency = db.Column(db.Float)
    cycle_life = db.Column(db.Integer)

class Inverter(db.Model):
    __tablename__ = 'inverter'
    id = db.Column(db.Integer, primary_key=True)
    manufacturer = db.Column(db.String(50))
    model = db.Column(db.String(50))
    rated_power = db.Column(db.Float)
    surge_power = db.Column(db.Float)
    battery_voltage = db.Column(db.Float)
    mppt_voltage_min = db.Column(db.Float)
    mppt_voltage_max = db.Column(db.Float)
    max_pv_voltage = db.Column(db.Float)
    max_pv_current = db.Column(db.Float)
    ac_voltage = db.Column(db.Float)
    efficiency = db.Column(db.Float)

class ChargeController(db.Model):
    __tablename__ = 'charge_controller'
    id = db.Column(db.Integer, primary_key=True)
    manufacturer = db.Column(db.String(50))
    model = db.Column(db.String(50))
    max_pv_voltage = db.Column(db.Float)
    max_pv_current = db.Column(db.Float)
    battery_voltage = db.Column(db.Float)
    rated_charge_current = db.Column(db.Float)
    efficiency = db.Column(db.Float)
    mppt = db.Column(db.Boolean, default=True)