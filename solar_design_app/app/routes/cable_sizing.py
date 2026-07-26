from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Project
from app.utils.calculations import size_solar_array, size_battery_bank, size_inverter

cable_sizing_bp = Blueprint('cable_sizing', __name__, url_prefix='/project/<int:project_id>/cables')

@cable_sizing_bp.route('')
@login_required
def index(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return "Unauthorized", 403
    # Compute cable sizes for each segment (simplified)
    array = size_solar_array(project_id)
    battery = size_battery_bank(project_id)
    inverter = size_inverter(project_id)

    segments = []
    # Panel to combiner
    if array:
        current = array['panel'].imp * array['parallel']
        voltage = array['panel'].vmp * array['series']
        segments.append({
            'from': 'Solar Panels',
            'to': 'Combiner Box',
            'current': current,
            'voltage': voltage,
            'cable_size': '6 mm²',  # placeholder
            'color': 'Red/Black'
        })
    # Combiner to controller
    # ... etc.

    return render_template('cable_sizing.html', project=project, segments=segments)