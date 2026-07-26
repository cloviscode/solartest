from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models import Project

solar_resource_bp = Blueprint('solar_resource', __name__, url_prefix='/project/<int:project_id>/resource')

@solar_resource_bp.route('', methods=['GET', 'POST'])
@login_required
def index(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        flash('Unauthorized')
        return redirect(url_for('dashboard.index'))
    if request.method == 'POST':
        project.peak_sun_hours = float(request.form['peak_sun_hours'])
        project.ambient_temp = float(request.form['ambient_temp'])
        project.system_loss = float(request.form['system_loss'])
        project.panel_tilt = float(request.form['panel_tilt'])
        project.backup_days = int(request.form['backup_days'])
        project.system_voltage = int(request.form['system_voltage'])
        db.session.commit()
        flash('Solar resource settings updated')
        return redirect(url_for('project.detail', id=project_id))
    return render_template('solar_resource.html', project=project)