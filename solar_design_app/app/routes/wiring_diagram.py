from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Project
from app.utils.calculations import size_solar_array, size_battery_bank, size_inverter, size_charge_controller
import svgwrite

wiring_diagram_bp = Blueprint('wiring_diagram', __name__, url_prefix='/project/<int:project_id>/wiring')

@wiring_diagram_bp.route('')
@login_required
def index(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return "Unauthorized", 403
    svg = generate_wiring_diagram(project_id)
    return render_template('wiring_diagram.html', project=project, svg=svg)

def generate_wiring_diagram(project_id):
    dwg = svgwrite.Drawing(profile='tiny')
    dwg['viewBox'] = '0 0 1400 950'
    dwg['width'] = '100%'
    dwg['height'] = '100%'
    dwg.add(dwg.rect(insert=(0, 0), size=('100%', '100%'), fill='#f8f9fa'))

    # Get system data
    array = size_solar_array(project_id)
    battery = size_battery_bank(project_id)
    inverter = size_inverter(project_id)
    controller = size_charge_controller(project_id)

    # ---- Layout Constants ----
    bus_y_pos = 250          # Y position of horizontal bus lines
    component_y = 150        # Y position of components above the bus

    # ---- Define components with their X positions ----
    # Use explicit variable names to avoid index errors
    panel_comp = {'id': 'panels',    'x': 60,  'label': 'PV Array', 'color': '#0d6efd'}
    combiner_comp = {'id': 'combiner',  'x': 210, 'label': 'Combiner Box', 'color': '#6c757d'}
    isolator_comp = {'id': 'isolator',  'x': 340, 'label': 'DC Isolator', 'color': '#dc3545'}
    mppt_comp = {'id': 'mppt',      'x': 480, 'label': 'MPPT Controller', 'color': '#198754'}
    battery_comp = {'id': 'battery',   'x': 630, 'label': 'Battery Bank', 'color': '#ffc107'}
    inverter_comp = {'id': 'inverter',  'x': 800, 'label': 'Inverter', 'color': '#fd7e14'}
    db_comp = {'id': 'db',        'x': 960, 'label': 'AC DB', 'color': '#6f42c1'}
    loads_comp = {'id': 'loads',     'x': 1120, 'label': 'Loads', 'color': '#0dcaf0'}

    components = [panel_comp, combiner_comp, isolator_comp, mppt_comp,
                  battery_comp, inverter_comp, db_comp, loads_comp]

    # Draw components as rectangles with labels
    for comp in components:
        x = comp['x']
        y = component_y
        dwg.add(dwg.rect(insert=(x-40, y-20), size=(80, 40), rx=5, ry=5,
                         fill=comp['color'], stroke='black', stroke_width=1.5))
        # Multi‑line label
        lines = comp['label'].split(' ')
        if len(lines) == 1:
            dwg.add(dwg.text(comp['label'], insert=(x, y+5), text_anchor='middle',
                             fill='white', font_size='11', font_family='Arial'))
        else:
            for i, line in enumerate(lines):
                dwg.add(dwg.text(line, insert=(x, y - 5 + i*14), text_anchor='middle',
                                 fill='white', font_size='10', font_family='Arial'))

    # ---- Draw Horizontal Bus Lines ----
    pos_bus_y = bus_y_pos
    neg_bus_y = bus_y_pos + 30
    earth_bus_y = bus_y_pos + 60

    first_x = components[0]['x']
    last_x = components[-1]['x']
    # Positive bus
    dwg.add(dwg.line(start=(first_x-20, pos_bus_y), end=(last_x+20, pos_bus_y),
                     stroke='red', stroke_width=3))
    dwg.add(dwg.text('DC+', insert=(first_x-20, pos_bus_y-5), fill='red', font_size='10', font_weight='bold'))
    # Negative bus
    dwg.add(dwg.line(start=(first_x-20, neg_bus_y), end=(last_x+20, neg_bus_y),
                     stroke='blue', stroke_width=3))
    dwg.add(dwg.text('DC-', insert=(first_x-20, neg_bus_y-5), fill='blue', font_size='10', font_weight='bold'))
    # Earth bus (dashed)
    dwg.add(dwg.line(start=(first_x-20, earth_bus_y), end=(last_x+20, earth_bus_y),
                     stroke='green', stroke_width=2, stroke_dasharray='6,4'))

    # ---- Draw Connections from components to buses ----
    for comp in components:
        x = comp['x']
        # Drop from component bottom to buses (positive and negative)
        if comp['id'] not in ['db', 'loads']:  # DC side
            # Positive
            dwg.add(dwg.line(start=(x, component_y+20), end=(x, pos_bus_y),
                             stroke='red', stroke_width=2))
            dwg.add(dwg.circle(center=(x, pos_bus_y), r=3, fill='red'))
            # Negative
            dwg.add(dwg.line(start=(x+15, component_y+20), end=(x+15, neg_bus_y),
                             stroke='blue', stroke_width=2))
            dwg.add(dwg.circle(center=(x+15, neg_bus_y), r=3, fill='blue'))

    # ---- AC Connections (Inverter → DB → Loads) ----
    inv_x = inverter_comp['x']
    db_x = db_comp['x']
    load_x = loads_comp['x']

    # Inverter to DB (AC side)
    dwg.add(dwg.line(start=(inv_x+40, component_y), end=(db_x-40, component_y),
                     stroke='brown', stroke_width=2))
    dwg.add(dwg.text('L', insert=((inv_x+db_x)//2, component_y-8), fill='brown', font_size='10'))
    dwg.add(dwg.line(start=(inv_x+40, component_y+12), end=(db_x-40, component_y+12),
                     stroke='blue', stroke_width=2))
    dwg.add(dwg.text('N', insert=((inv_x+db_x)//2, component_y+4), fill='blue', font_size='10'))
    dwg.add(dwg.line(start=(inv_x+40, component_y+24), end=(db_x-40, component_y+24),
                     stroke='green', stroke_width=2, stroke_dasharray='4,2'))
    dwg.add(dwg.text('E', insert=((inv_x+db_x)//2, component_y+16), fill='green', font_size='10'))

    # DB to Loads
    dwg.add(dwg.line(start=(db_x+40, component_y), end=(load_x-40, component_y),
                     stroke='brown', stroke_width=2))
    dwg.add(dwg.line(start=(db_x+40, component_y+12), end=(load_x-40, component_y+12),
                     stroke='blue', stroke_width=2))
    dwg.add(dwg.line(start=(db_x+40, component_y+24), end=(load_x-40, component_y+24),
                     stroke='green', stroke_width=2, stroke_dasharray='4,2'))

    # ---- Panel strings (above the array component) ----
    if array:
        panels_x = panel_comp['x']
        strings = min(array.get('parallel', 1), 4)
        panels_per_string = min(array.get('series', 1), 4)
        for s in range(strings):
            x = panels_x - 60 + s * 50
            for p in range(panels_per_string):
                y = 60 + p * 30
                dwg.add(dwg.rect(insert=(x, y), size=(30, 20), rx=2, ry=2,
                                 fill='#0d6efd', stroke='black'))
                dwg.add(dwg.text('PV', insert=(x+15, y+14), text_anchor='middle',
                                 fill='white', font_size='7'))
            # Series connections
            for p in range(panels_per_string-1):
                dwg.add(dwg.line(start=(x+15, 60 + p*30 + 20),
                                 end=(x+15, 60 + (p+1)*30),
                                 stroke='red', stroke_width=1.5))
        # Parallel connections
        for s in range(strings-1):
            x1 = panels_x - 60 + s * 50 + 30
            x2 = panels_x - 60 + (s+1) * 50
            y = 60 + (panels_per_string-1)*30 + 20
            dwg.add(dwg.line(start=(x1, y), end=(x2, y), stroke='red', stroke_width=1.5))
        dwg.add(dwg.text(f'{array["series"]}S {array["parallel"]}P', insert=(panels_x, 45),
                         text_anchor='middle', fill='black', font_size='12'))

    # ---- Battery bank details ----
    if battery:
        batt_x = battery_comp['x']
        series = battery.get('series', 1)
        parallel = battery.get('parallel', 1)
        for s in range(min(series, 3)):
            for p in range(min(parallel, 3)):
                x = batt_x - 30 + p * 35
                y = 60 + s * 25
                dwg.add(dwg.rect(insert=(x, y), size=(20, 15), rx=2, ry=2,
                                 fill='#ffc107', stroke='black'))
                dwg.add(dwg.text('B', insert=(x+10, y+11), text_anchor='middle',
                                 fill='black', font_size='7'))
        dwg.add(dwg.text(f'{series}S {parallel}P', insert=(batt_x, 45),
                         text_anchor='middle', fill='black', font_size='12'))

    # ---- Fuses and protection ----
    # DC fuse between combiner and isolator (on positive bus)
    fuse_x = (combiner_comp['x'] + isolator_comp['x']) // 2
    dwg.add(dwg.rect(insert=(fuse_x-8, pos_bus_y-5), size=(16, 10), rx=2, ry=2,
                     fill='#dc3545', stroke='black'))
    dwg.add(dwg.text('F', insert=(fuse_x, pos_bus_y+2), text_anchor='middle', fill='white', font_size='8'))
    dwg.add(dwg.text('10A', insert=(fuse_x, pos_bus_y+20), text_anchor='middle', fill='black', font_size='8'))

    # Battery fuse
    bfuse_x = (mppt_comp['x'] + battery_comp['x']) // 2
    dwg.add(dwg.rect(insert=(bfuse_x-8, pos_bus_y-5), size=(16, 10), rx=2, ry=2,
                     fill='#dc3545', stroke='black'))
    dwg.add(dwg.text('F', insert=(bfuse_x, pos_bus_y+2), text_anchor='middle', fill='white', font_size='8'))
    dwg.add(dwg.text('50A', insert=(bfuse_x, pos_bus_y+20), text_anchor='middle', fill='black', font_size='8'))

    # ---- Earthing connections ----
    for comp in components:
        if comp['id'] in ['panels', 'combiner', 'mppt', 'battery', 'inverter', 'db']:
            x = comp['x']
            dwg.add(dwg.line(start=(x, component_y+32), end=(x, earth_bus_y),
                             stroke='green', stroke_width=1.5, stroke_dasharray='4,2'))

    # ---- Arrow on positive bus (current flow direction) ----
    last_x = components[-1]['x']
    dwg.add(dwg.polygon(points=[(last_x+20, pos_bus_y-6),
                                (last_x+30, pos_bus_y),
                                (last_x+20, pos_bus_y+6)],
                        fill='red'))
    dwg.add(dwg.text('→', insert=(last_x+35, pos_bus_y+5), fill='red', font_size='16'))

    # ---- Legend ----
    legend_x, legend_y = 30, 750
    dwg.add(dwg.text('LEGEND', insert=(legend_x, legend_y), fill='black', font_size='16', font_weight='bold'))
    items = [
        ('red', 'DC+ Bus'),
        ('blue', 'DC- Bus'),
        ('brown', 'AC Live'),
        ('blue', 'AC Neutral'),
        ('green', 'Earth'),
        ('#dc3545', 'Fuse/Breaker'),
        ('#6c757d', 'Combiner/Isolator')
    ]
    for i, (col, label) in enumerate(items):
        y = legend_y + 25 + i*22
        if col in ['red', 'blue', 'brown', 'green']:
            dwg.add(dwg.line(start=(legend_x, y+5), end=(legend_x+30, y+5), stroke=col, stroke_width=3))
        else:
            dwg.add(dwg.rect(insert=(legend_x, y-2), size=(30, 14), fill=col))
        dwg.add(dwg.text(label, insert=(legend_x+40, y+8), fill='black', font_size='11'))

    # Title
    dwg.add(dwg.text('Solar PV System – Detailed Wiring Diagram', insert=(700, 35),
                     text_anchor='middle', fill='#2c3e50', font_size='22', font_weight='bold'))

    return dwg.tostring()