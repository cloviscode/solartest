from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Project, SolarPanel
from app.utils.calculations import size_solar_array

panel_selection_bp = Blueprint('panel_selection', __name__, url_prefix='/project/<int:project_id>/panel')

@panel_selection_bp.route('')
@login_required
def index(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        flash('Unauthorized')
        return redirect(url_for('dashboard.index'))
    panels = SolarPanel.query.all()
    selected = SolarPanel.query.get(project.selected_panel_id)
    sizing = size_solar_array(project_id)
    return render_template('panel_selection.html', project=project, panels=panels, selected=selected, sizing=sizing)

@panel_selection_bp.route('/select/<int:panel_id>', methods=['POST'])
@login_required
def select(project_id, panel_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    panel = SolarPanel.query.get_or_404(panel_id)
    project.selected_panel_id = panel.id
    db.session.commit()
    sizing = size_solar_array(project_id)
    return jsonify({'success': True, 'sizing': sizing_to_dict(sizing)})

def sizing_to_dict(s):
    if not s:
        return {}
    return {
        'panel': {
            'id': s['panel'].id,
            'manufacturer': s['panel'].manufacturer,
            'model': s['panel'].model,
            'rated_power': s['panel'].rated_power
        },
        'num_panels': s['num_panels'],
        'series': s['series'],
        'parallel': s['parallel'],
        'total_watts': s['total_watts'],
        'required_watts': s['required_watts']
    }