from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Project, Room, Appliance, LoadCalculation
from app.utils.calculations import calculate_house_load

house_load_bp = Blueprint('house_load', __name__, url_prefix='/project/<int:project_id>/load')

@house_load_bp.route('')
@login_required
def index(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return "Unauthorized", 403
    rooms = Room.query.filter_by(project_id=project_id).all()
    appliances = Appliance.query.filter_by(project_id=project_id).all()
    load_calc = LoadCalculation.query.filter_by(project_id=project_id).first()
    return render_template('house_load.html', project=project, rooms=rooms, appliances=appliances, load_calc=load_calc)

@house_load_bp.route('/room/add', methods=['POST'])
@login_required
def add_room(project_id):
    data = request.get_json()
    name = data.get('name')
    if not name:
        return jsonify({'error': 'Room name required'}), 400
    room = Room(project_id=project_id, name=name)
    db.session.add(room)
    db.session.commit()
    return jsonify({'id': room.id, 'name': room.name})

@house_load_bp.route('/appliance/add', methods=['POST'])
@login_required
def add_appliance(project_id):
    data = request.get_json(silent=True) or request.form
    name = data.get('name')
    if not name:
        return jsonify({'error': 'Appliance name is required'}), 400

    try:
        room_id = data.get('room_id') or None
        quantity = int(data.get('quantity', 1) or 1)
        power_watts = float(data.get('power_watts') or 0)
        surge_watts = float(data.get('surge_watts') or 0)
        hours_day = float(data.get('hours_day') or 0)
        hours_night = float(data.get('hours_night') or 0)
    except (TypeError, ValueError):
        return jsonify({'error': 'Invalid numeric value in appliance data'}), 400

    appliance = Appliance(
        project_id=project_id,
        room_id=room_id,
        name=name,
        quantity=quantity,
        power_watts=power_watts,
        surge_watts=surge_watts,
        hours_day=hours_day,
        hours_night=hours_night,
        priority=data.get('priority', 'Non-Essential')
    )
    db.session.add(appliance)
    db.session.commit()
    # Recalculate load
    load = calculate_house_load(project_id)
    return jsonify({'success': True, 'appliance': {
        'id': appliance.id,
        'room_name': appliance.room.name if appliance.room else '',
        'name': appliance.name,
        'quantity': appliance.quantity,
        'power_watts': appliance.power_watts,
        'surge_watts': appliance.surge_watts,
        'hours_day': appliance.hours_day,
        'hours_night': appliance.hours_night,
        'priority': appliance.priority,
        'created_at': appliance.created_at.isoformat() if getattr(appliance, 'created_at', None) else None
    }, 'load': load_to_dict(load)})

@house_load_bp.route('/appliance/<int:app_id>', methods=['PUT', 'DELETE'])
@login_required
def update_appliance(project_id, app_id):
    app = Appliance.query.get_or_404(app_id)
    if app.project_id != project_id:
        return jsonify({'error': 'Unauthorized'}), 403
    if request.method == 'DELETE':
        db.session.delete(app)
        db.session.commit()
        load = calculate_house_load(project_id)
        return jsonify({'success': True, 'load': load_to_dict(load)})
    # PUT
    data = request.get_json()
    app.name = data.get('name', app.name)
    app.quantity = data.get('quantity', app.quantity)
    app.power_watts = data.get('power_watts', app.power_watts)
    app.surge_watts = data.get('surge_watts', app.surge_watts)
    app.hours_day = data.get('hours_day', app.hours_day)
    app.hours_night = data.get('hours_night', app.hours_night)
    app.priority = data.get('priority', app.priority)
    db.session.commit()
    load = calculate_house_load(project_id)
    return jsonify({'success': True, 'load': load_to_dict(load)})

def load_to_dict(load):
    if not load:
        return {}
    return {
        'total_connected_load': load.total_connected_load,
        'running_load': load.running_load,
        'peak_load': load.peak_load,
        'day_energy_kwh': load.day_energy_kwh,
        'night_energy_kwh': load.night_energy_kwh,
        'total_energy_kwh': load.total_energy_kwh,
        'weekly_kwh': load.weekly_kwh,
        'monthly_kwh': load.monthly_kwh,
        'annual_kwh': load.annual_kwh,
        'calculated_at': load.calculated_at.isoformat() if getattr(load, 'calculated_at', None) else None
    }