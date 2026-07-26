import csv
import os
from app import db
from app.models import SolarPanel, Battery, Inverter, ChargeController

def seed_panels():
    csv_path = os.path.join(os.path.dirname(__file__), 'panels.csv')
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            panel = SolarPanel(
                manufacturer=row['manufacturer'],
                model=row['model'],
                rated_power=float(row['rated_power']),
                voc=float(row['voc']),
                vmp=float(row['vmp']),
                isc=float(row['isc']),
                imp=float(row['imp']),
                efficiency=float(row['efficiency']),
                dimensions=row['dimensions'],
                weight=float(row['weight']),
                cell_type=row['cell_type'],
                temp_coeff=float(row['temp_coeff'])
            )
            db.session.add(panel)
    db.session.commit()

def seed_batteries():
    csv_path = os.path.join(os.path.dirname(__file__), 'batteries.csv')
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            battery = Battery(
                manufacturer=row['manufacturer'],
                model=row['model'],
                voltage=float(row['voltage']),
                capacity_ah=float(row['capacity_ah']),
                energy_kwh=float(row['energy_kwh']),
                chemistry=row['chemistry'],
                max_charge_current=float(row['max_charge_current']),
                max_discharge_current=float(row['max_discharge_current']),
                dod=float(row['dod']),
                efficiency=float(row['efficiency']),
                cycle_life=int(row['cycle_life'])
            )
            db.session.add(battery)
    db.session.commit()

def seed_inverters():
    csv_path = os.path.join(os.path.dirname(__file__), 'inverters.csv')
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            inverter = Inverter(
                manufacturer=row['manufacturer'],
                model=row['model'],
                rated_power=float(row['rated_power']),
                surge_power=float(row['surge_power']),
                battery_voltage=float(row['battery_voltage']),
                mppt_voltage_min=float(row['mppt_voltage_min']),
                mppt_voltage_max=float(row['mppt_voltage_max']),
                max_pv_voltage=float(row['max_pv_voltage']),
                max_pv_current=float(row['max_pv_current']),
                ac_voltage=float(row['ac_voltage']),
                efficiency=float(row['efficiency'])
            )
            db.session.add(inverter)
    db.session.commit()

def seed_controllers():
    controllers = [
        # Victron (12/24/48V compatible, but we set battery_voltage=12 as placeholder; actual system voltage will be matched in logic)
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 75/15', 'max_pv_voltage':75, 'max_pv_current':15, 'battery_voltage':12, 'rated_charge_current':15, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 100/20', 'max_pv_voltage':100, 'max_pv_current':20, 'battery_voltage':12, 'rated_charge_current':20, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 100/30', 'max_pv_voltage':100, 'max_pv_current':30, 'battery_voltage':12, 'rated_charge_current':30, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 100/50', 'max_pv_voltage':100, 'max_pv_current':50, 'battery_voltage':12, 'rated_charge_current':50, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 150/35', 'max_pv_voltage':150, 'max_pv_current':35, 'battery_voltage':12, 'rated_charge_current':35, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 150/45', 'max_pv_voltage':150, 'max_pv_current':45, 'battery_voltage':12, 'rated_charge_current':45, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 150/60', 'max_pv_voltage':150, 'max_pv_current':60, 'battery_voltage':12, 'rated_charge_current':60, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 150/70', 'max_pv_voltage':150, 'max_pv_current':70, 'battery_voltage':12, 'rated_charge_current':70, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 150/85', 'max_pv_voltage':150, 'max_pv_current':85, 'battery_voltage':12, 'rated_charge_current':85, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 150/100', 'max_pv_voltage':150, 'max_pv_current':100, 'battery_voltage':12, 'rated_charge_current':100, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 250/60', 'max_pv_voltage':250, 'max_pv_current':60, 'battery_voltage':12, 'rated_charge_current':60, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 250/70', 'max_pv_voltage':250, 'max_pv_current':70, 'battery_voltage':12, 'rated_charge_current':70, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 250/85', 'max_pv_voltage':250, 'max_pv_current':85, 'battery_voltage':12, 'rated_charge_current':85, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Victron', 'model':'SmartSolar MPPT 250/100', 'max_pv_voltage':250, 'max_pv_current':100, 'battery_voltage':12, 'rated_charge_current':100, 'efficiency':98, 'mppt':True},
        # Outback
        {'manufacturer':'Outback', 'model':'FLEXmax 60', 'max_pv_voltage':150, 'max_pv_current':60, 'battery_voltage':12, 'rated_charge_current':60, 'efficiency':97, 'mppt':True},
        {'manufacturer':'Outback', 'model':'FLEXmax 80', 'max_pv_voltage':150, 'max_pv_current':80, 'battery_voltage':12, 'rated_charge_current':80, 'efficiency':97, 'mppt':True},
        # EPEVER
        {'manufacturer':'EPEVER', 'model':'Tracer 4210AN', 'max_pv_voltage':100, 'max_pv_current':40, 'battery_voltage':12, 'rated_charge_current':40, 'efficiency':97, 'mppt':True},
        {'manufacturer':'EPEVER', 'model':'Tracer 6415AN', 'max_pv_voltage':150, 'max_pv_current':60, 'battery_voltage':12, 'rated_charge_current':60, 'efficiency':97, 'mppt':True},
        {'manufacturer':'EPEVER', 'model':'Tracer 8420AN', 'max_pv_voltage':200, 'max_pv_current':80, 'battery_voltage':12, 'rated_charge_current':80, 'efficiency':97, 'mppt':True},
        # Morningstar
        {'manufacturer':'Morningstar', 'model':'TriStar MPPT 45', 'max_pv_voltage':150, 'max_pv_current':45, 'battery_voltage':12, 'rated_charge_current':45, 'efficiency':98, 'mppt':True},
        {'manufacturer':'Morningstar', 'model':'TriStar MPPT 60', 'max_pv_voltage':150, 'max_pv_current':60, 'battery_voltage':12, 'rated_charge_current':60, 'efficiency':98, 'mppt':True},
        # MidNite
        {'manufacturer':'MidNite', 'model':'Classic 150', 'max_pv_voltage':150, 'max_pv_current':80, 'battery_voltage':12, 'rated_charge_current':80, 'efficiency':98, 'mppt':True},
        {'manufacturer':'MidNite', 'model':'Classic 200', 'max_pv_voltage':200, 'max_pv_current':80, 'battery_voltage':12, 'rated_charge_current':80, 'efficiency':98, 'mppt':True},
        {'manufacturer':'MidNite', 'model':'Classic 250', 'max_pv_voltage':250, 'max_pv_current':80, 'battery_voltage':12, 'rated_charge_current':80, 'efficiency':98, 'mppt':True},
    ]
    for c in controllers:
        cc = ChargeController(**c)
        db.session.add(cc)
    db.session.commit()