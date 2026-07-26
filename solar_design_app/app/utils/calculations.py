import math
from app import db
from app.models import Project, LoadCalculation, Appliance, SolarPanel, Battery, Inverter, ChargeController

def calculate_house_load(project_id):
    project = Project.query.get(project_id)
    if not project:
        return None

    appliances = Appliance.query.filter_by(project_id=project_id).all()
    total_connected = 0.0
    running = 0.0
    peak = 0.0
    day_energy = 0.0
    night_energy = 0.0

    for app in appliances:
        qty = app.quantity
        power = app.power_watts
        surge = app.surge_watts or 0
        total_connected += power * qty
        running += power * qty
        day_energy += power * qty * app.hours_day
        night_energy += power * qty * app.hours_night
        peak += max(power, surge) * qty

    total_energy = day_energy + night_energy
    load_calc = LoadCalculation.query.filter_by(project_id=project_id).first()
    if not load_calc:
        load_calc = LoadCalculation(project_id=project_id)

    load_calc.total_connected_load = total_connected
    load_calc.running_load = running
    load_calc.peak_load = peak
    load_calc.day_energy_kwh = day_energy / 1000
    load_calc.night_energy_kwh = night_energy / 1000
    load_calc.total_energy_kwh = total_energy / 1000
    load_calc.weekly_kwh = (total_energy * 7) / 1000
    load_calc.monthly_kwh = (total_energy * 30.4) / 1000
    load_calc.annual_kwh = (total_energy * 365) / 1000
    from datetime import datetime
    load_calc.calculated_at = datetime.utcnow()

    db.session.add(load_calc)
    db.session.commit()

    # Update project cached values
    project.day_consumption_kwh = day_energy / 1000
    project.night_consumption_kwh = night_energy / 1000
    project.daily_consumption_kwh = total_energy / 1000
    db.session.commit()

    return load_calc

def recommend_panel(required_wattage):
    # Recommend the highest wattage panel that can meet or exceed requirement
    panels = SolarPanel.query.order_by(SolarPanel.rated_power.desc()).all()
    for p in panels:
        if p.rated_power * 0.9 <= required_wattage:  # allow some margin
            return p
    return panels[0] if panels else None

def recommend_battery(night_kwh, backup_days):
    # Find battery that best matches required capacity
    batteries = Battery.query.order_by(Battery.energy_kwh).all()
    # Simple: return the one with closest energy_kwh to requirement
    required = night_kwh * backup_days / 0.8  # assume 80% DoD
    best = None
    best_diff = float('inf')
    for b in batteries:
        diff = abs(b.energy_kwh - required)
        if diff < best_diff:
            best_diff = diff
            best = b
    return best

def recommend_inverter(required_power, system_voltage):
    inv = Inverter.query.filter(
        Inverter.rated_power >= required_power,
        Inverter.battery_voltage == system_voltage
    ).order_by(Inverter.rated_power).first()
    if not inv:
        # fallback: any inverter with enough power
        inv = Inverter.query.filter(Inverter.rated_power >= required_power).order_by(Inverter.rated_power).first()
    return inv

def get_array_config(project_id):
    # This function computes series/parallel based on selected panel and system voltage
    project = Project.query.get(project_id)
    if not project or not project.selected_panel_id:
        return None
    panel = SolarPanel.query.get(project.selected_panel_id)
    if not panel:
        return None
    # We need total panels from sizing
    load_calc = LoadCalculation.query.filter_by(project_id=project_id).first()
    if not load_calc:
        return None
    daily_kwh = load_calc.total_energy_kwh
    psh = project.peak_sun_hours
    loss = project.system_loss / 100
    required_dc_energy = daily_kwh / (1 - loss)  # kWh
    required_array_power = required_dc_energy / psh  # kW
    required_watts = required_array_power * 1000
    num_panels = math.ceil(required_watts / panel.rated_power)

    # Determine series/parallel: want array voltage close to system voltage * 1.2 (for MPPT)
    target_v = project.system_voltage * 1.2
    series = max(1, int(round(target_v / panel.vmp)))
    # Ensure max PV voltage not exceeded (e.g., inverter max)
    # We'll check later; for now just compute
    parallel = math.ceil(num_panels / series)
    # Adjust if total panels exceed requirement
    total_panels = series * parallel
    return {
        'series': series,
        'parallel': parallel,
        'total_panels': total_panels,
        'total_watts': total_panels * panel.rated_power
    }

def size_solar_array(project_id):
    project = Project.query.get(project_id)
    load_calc = LoadCalculation.query.filter_by(project_id=project_id).first()
    if not load_calc:
        return None
    daily_kwh = load_calc.total_energy_kwh
    psh = project.peak_sun_hours
    loss = project.system_loss / 100
    required_dc_energy = daily_kwh / (1 - loss)
    required_array_power = required_dc_energy / psh
    required_watts = required_array_power * 1000

    panel = SolarPanel.query.get(project.selected_panel_id)
    if not panel:
        panel = recommend_panel(required_watts)
        if panel:
            project.selected_panel_id = panel.id
            db.session.commit()
    if not panel:
        return None

    config = get_array_config(project_id)
    if not config:
        return None

    return {
        'panel': panel,
        'num_panels': config['total_panels'],
        'series': config['series'],
        'parallel': config['parallel'],
        'total_watts': config['total_watts'],
        'required_watts': required_watts,
        'calculated_at': getattr(load_calc, 'calculated_at', None)
    }

def size_battery_bank(project_id):
    project = Project.query.get(project_id)
    load_calc = LoadCalculation.query.filter_by(project_id=project_id).first()
    if not load_calc:
        return None
    night_kwh = load_calc.night_energy_kwh
    backup = project.backup_days

    battery = Battery.query.get(project.selected_battery_id)
    if not battery:
        battery = recommend_battery(night_kwh, backup)
        if battery:
            project.selected_battery_id = battery.id
            db.session.commit()
    if not battery:
        return None

    sys_voltage = project.system_voltage
    series = max(1, int(round(sys_voltage / battery.voltage)))
    bank_voltage = series * battery.voltage
    energy_per_string = bank_voltage * battery.capacity_ah / 1000
    required_usable = night_kwh * backup / (battery.dod * battery.efficiency)
    strings = math.ceil(required_usable / energy_per_string)
    total_batteries = series * strings
    total_capacity_ah = strings * battery.capacity_ah
    total_energy_kwh = bank_voltage * total_capacity_ah / 1000
    usable_energy = total_energy_kwh * battery.dod * battery.efficiency
    backup_hours = usable_energy / (night_kwh / 24) if night_kwh > 0 else 0

    return {
        'battery': battery,
        'series': series,
        'parallel': strings,
        'total_batteries': total_batteries,
        'bank_voltage': bank_voltage,
        'total_capacity_ah': total_capacity_ah,
        'total_energy_kwh': total_energy_kwh,
        'usable_energy_kwh': usable_energy,
        'backup_hours': backup_hours,
        'calculated_at': getattr(load_calc, 'calculated_at', None)
    }

def size_inverter(project_id):
    project = Project.query.get(project_id)
    load_calc = LoadCalculation.query.filter_by(project_id=project_id).first()
    if not load_calc:
        return None
    peak = load_calc.peak_load
    running = load_calc.running_load
    margin = peak * 1.2

    inverter = Inverter.query.get(project.selected_inverter_id)
    if not inverter:
        inverter = recommend_inverter(margin, project.system_voltage)
        if inverter:
            project.selected_inverter_id = inverter.id
            db.session.commit()
    if not inverter:
        return None

    compatible = inverter.rated_power >= running and inverter.surge_power >= peak
    num = 1
    if not compatible:
        # try 2 units
        if inverter.rated_power * 2 >= running and inverter.surge_power * 2 >= peak:
            num = 2
            compatible = True
    return {
        'inverter': inverter,
        'num_inverters': num,
        'compatible': compatible,
        'margin_percent': (inverter.rated_power - running) / running * 100 if running else 0,
        'calculated_at': getattr(load_calc, 'calculated_at', None)
    }

def size_charge_controller(project_id):
    project = Project.query.get(project_id)
    if not project:
        return None
    # Check if selected inverter has integrated MPPT
    inverter = Inverter.query.get(project.selected_inverter_id)
    if inverter and inverter.mppt_voltage_min and inverter.mppt_voltage_max:
        return {
            'controller': None,
            'integrated': True,
            'inverter': inverter,
            'message': 'This inverter has a built-in MPPT charge controller.'
        }
    # Otherwise, size a standalone MPPT controller
    array_info = size_solar_array(project_id)
    if not array_info:
        return None
    panel = array_info['panel']
    series = array_info['series']
    parallel = array_info['parallel']
    total_imp = panel.imp * parallel
    max_voc = panel.voc * series * 1.15  # temperature factor

    # Find a controller that can handle this array
    controllers = ChargeController.query.filter(
        ChargeController.max_pv_voltage >= max_voc,
        ChargeController.rated_charge_current >= total_imp * 1.25
    ).order_by(ChargeController.rated_charge_current).all()
    if controllers:
        controller = controllers[0]
        return {
            'controller': controller,
            'max_pv_voltage': max_voc,
            'charge_current': total_imp * 1.25,
            'integrated': False
        }
    else:
        # Try to suggest using multiple controllers in parallel?
        # Or suggest selecting a hybrid inverter.
        return {
            'controller': None,
            'integrated': False,
            'error': 'No suitable standalone MPPT controller found. Consider using a hybrid inverter with built-in MPPT, or split the array into multiple strings with separate controllers.'
        }