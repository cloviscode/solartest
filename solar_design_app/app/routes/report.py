from flask import Blueprint, render_template, send_file
from flask_login import login_required, current_user
from app.models import Project, Appliance
from app.utils.calculations import calculate_house_load, size_solar_array, size_battery_bank, size_inverter, size_charge_controller
from app.utils.helpers import generate_bom_items
from app.utils.pdf_generator import generate_pdf_report
from datetime import datetime
import io

report_bp = Blueprint('report', __name__, url_prefix='/project/<int:project_id>/report')

@report_bp.route('')
@login_required
def preview(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return "Unauthorized", 403
    context = build_report_context(project_id)
    return render_template('report_preview.html', project=project, **context)

@report_bp.route('/pdf')
@login_required
def pdf(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return "Unauthorized", 403
    context = build_report_context(project_id)
    pdf_bytes = generate_pdf_report(project, context)
    return send_file(io.BytesIO(pdf_bytes), as_attachment=True, download_name=f"Solar_Report_{project.name}_{project.id}.pdf")

def build_report_context(project_id):
    project = Project.query.get(project_id)
    # Force load calculation to ensure latest data
    load = calculate_house_load(project_id)
    # Get all appliances with room names
    appliances = Appliance.query.filter_by(project_id=project_id).all()
    appliance_list = []
    for app in appliances:
        appliance_list.append({
            'room': app.room.name if app.room else 'Unassigned',
            'name': app.name,
            'quantity': app.quantity,
            'power': app.power_watts,
            'surge': app.surge_watts,
            'hours_day': app.hours_day,
            'hours_night': app.hours_night,
            'priority': app.priority,
            'daily_energy': (app.power_watts * app.quantity * (app.hours_day + app.hours_night)) / 1000
        })
    # Sizing data
    array = size_solar_array(project_id)
    battery = size_battery_bank(project_id)
    inverter = size_inverter(project_id)
    controller = size_charge_controller(project_id)
    bom_items = generate_bom_items(project_id)

    context = {
        'load': load,
        'appliances': appliance_list,
        'array': array,
        'battery': battery,
        'inverter': inverter,
        'controller': controller,
        'bom_items': bom_items,
        'generated_date': datetime.now().strftime('%Y-%m-%d %H:%M'),
        # 'project' intentionally excluded to avoid duplicate keyword when
        # calling render_template(project=project, **context)
        'day_energy': project.day_consumption_kwh,
        'night_energy': project.night_consumption_kwh,
        'total_daily_energy': project.daily_consumption_kwh,
    }
    return context