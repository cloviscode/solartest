from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Project
import svgwrite

sld_bp = Blueprint('sld', __name__, url_prefix='/project/<int:project_id>/sld')

@sld_bp.route('')
@login_required
def index(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return "Unauthorized", 403
    svg = generate_sld(project_id)
    return render_template('sld.html', project=project, svg=svg)

def generate_sld(project_id):
    dwg = svgwrite.Drawing(size=('900px', '300px'), profile='tiny')
    dwg.add(dwg.rect(insert=(0, 0), size=('100%', '100%'), fill='#f8f9fa'))

    # Single-line components
    components = [
        {'label': 'PV Array', 'x': 80, 'y': 150},
        {'label': 'DC Disconnect', 'x': 230, 'y': 150},
        {'label': 'MPPT', 'x': 380, 'y': 150},
        {'label': 'Battery', 'x': 530, 'y': 150},
        {'label': 'Inverter', 'x': 680, 'y': 150},
        {'label': 'AC Loads', 'x': 830, 'y': 150}
    ]

    # Draw symbols (simple circles for single-line)
    for comp in components:
        dwg.add(dwg.circle(center=(comp['x'], comp['y']), r=25, fill='#0d6efd', stroke='black'))
        dwg.add(dwg.text(comp['label'], insert=(comp['x'], comp['y']+5),
                         text_anchor='middle', fill='white', font_size='10'))

    # Draw single line connecting
    line_points = []
    for comp in components:
        line_points.append((comp['x']+25, comp['y']))
    # Remove last point offset
    for i in range(len(line_points)-1):
        x1, y1 = line_points[i]
        x2, y2 = components[i+1]['x']-25, components[i+1]['y']
        dwg.add(dwg.line(start=(x1, y1), end=(x2, y2), stroke='black', stroke_width=3))

    # Add voltage labels
    dwg.add(dwg.text('600V DC', insert=(150, 120), fill='black', font_size='12'))
    dwg.add(dwg.text('48V DC', insert=(450, 120), fill='black', font_size='12'))
    dwg.add(dwg.text('230V AC', insert=(750, 120), fill='black', font_size='12'))

    # Title
    dwg.add(dwg.text('Single-Line Diagram', insert=(450, 40),
                     text_anchor='middle', fill='#2c3e50', font_size='20', font_weight='bold'))

    return dwg.tostring()