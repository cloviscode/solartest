from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Project, Inverter
from app.utils.calculations import size_inverter

inverter_selection_bp = Blueprint('inverter_selection', __name__, url_prefix='/project/<int:project_id>/inverter')

@inverter_selection_bp.route('')
@login_required
def index(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        flash('Unauthorized')
        return redirect(url_for('dashboard.index'))
    inverters = Inverter.query.all()
    selected = Inverter.query.get(project.selected_inverter_id)
    sizing = size_inverter(project_id)
    return render_template('inverter_selection.html', project=project, inverters=inverters, selected=selected, sizing=sizing)

@inverter_selection_bp.route('/select/<int:inverter_id>', methods=['POST'])
@login_required
def select(project_id, inverter_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    inverter = Inverter.query.get_or_404(inverter_id)
    project.selected_inverter_id = inverter.id
    db.session.commit()
    sizing = size_inverter(project_id)
    def sizing_to_dict(s):
        if not s:
            return {}
        inv = s.get('inverter')
        return {
            'inverter': {
                'id': inv.id,
                'manufacturer': inv.manufacturer,
                'model': inv.model,
                'rated_power': inv.rated_power,
                'surge_power': inv.surge_power,
                'battery_voltage': inv.battery_voltage,
                'efficiency': inv.efficiency
            },
            'num_inverters': s.get('num_inverters'),
            'compatible': s.get('compatible'),
            'margin_percent': s.get('margin_percent'),
            'calculated_at': s.get('calculated_at')
        }

    return jsonify({'success': True, 'sizing': sizing_to_dict(sizing)})