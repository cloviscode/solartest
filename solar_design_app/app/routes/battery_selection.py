from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Project, Battery
from app.utils.calculations import size_battery_bank

# Define with the name used in __init__.py
battery_selection_bp = Blueprint('battery_selection', __name__, url_prefix='/project/<int:project_id>/battery')

@battery_selection_bp.route('')
@login_required
def index(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        flash('Unauthorized')
        return redirect(url_for('dashboard.index'))
    batteries = Battery.query.all()
    selected = Battery.query.get(project.selected_battery_id)
    sizing = size_battery_bank(project_id)
    return render_template('battery_selection.html', project=project, batteries=batteries, selected=selected, sizing=sizing)

@battery_selection_bp.route('/select/<int:battery_id>', methods=['POST'])
@login_required
def select(project_id, battery_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    battery = Battery.query.get_or_404(battery_id)
    project.selected_battery_id = battery.id
    db.session.commit()
    sizing = size_battery_bank(project_id)
    return jsonify({'success': True, 'sizing': sizing})