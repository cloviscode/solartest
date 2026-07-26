from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Project
from app.utils.calculations import size_solar_array, size_battery_bank, size_inverter

protective_devices_bp = Blueprint('protective_devices', __name__, url_prefix='/project/<int:project_id>/protection')

@protective_devices_bp.route('')
@login_required
def index(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return "Unauthorized", 403
    # Compute recommended devices for each section
    devices = []
    array = size_solar_array(project_id)
    if array:
        # PV string fuse
        current = array['panel'].isc * array['parallel'] * 1.25
        devices.append({
            'location': 'PV String',
            'type': 'Fuse',
            'rating': f"{round(current)}A",
            'voltage': f"{array['panel'].voc * array['series']}V",
            'model': 'gPV 1000V DC'
        })
    battery = size_battery_bank(project_id)
    if battery:
        current = battery['total_capacity_ah'] / battery['bank_voltage'] * 1.25
        devices.append({
            'location': 'Battery Bank',
            'type': 'Breaker',
            'rating': f"{round(current)}A",
            'voltage': f"{battery['bank_voltage']}V",
            'model': 'DC MCB'
        })
    # Add more as needed
    return render_template('protective_devices.html', project=project, devices=devices)