from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Project
from app.utils.calculations import size_charge_controller

charge_controller_bp = Blueprint('charge_controller', __name__, url_prefix='/project/<int:project_id>/controller')

@charge_controller_bp.route('')
@login_required
def index(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return "Unauthorized", 403
    result = size_charge_controller(project_id)
    return render_template('charge_controller.html', project=project, result=result)