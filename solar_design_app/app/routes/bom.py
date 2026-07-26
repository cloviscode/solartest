from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Project
from app.utils.calculations import size_solar_array, size_battery_bank, size_inverter, size_charge_controller
import math

bom_bp = Blueprint('bom', __name__, url_prefix='/project/<int:project_id>/bom')

@bom_bp.route('')
@login_required
def index(project_id):
    project = Project.query.get_or_404(project_id)
    if project.user_id != current_user.id:
        return "Unauthorized", 403

    # Get system data
    array = size_solar_array(project_id)
    battery = size_battery_bank(project_id)
    inverter = size_inverter(project_id)
    controller = size_charge_controller(project_id)

    # Build BOM items
    items = []

    # ---- 1. Solar Panels ----
    if array:
        panel = array['panel']
        qty = array['num_panels']
        items.append({
            'category': 'Solar Panels',
            'item': f"{panel.manufacturer} {panel.model}",
            'spec': f"{panel.rated_power}W, {panel.voc}Voc, {panel.vmp}Vmp, {panel.isc}Isc",
            'qty': qty,
            'unit': 'pcs',
            'notes': f"{array['series']} in series, {array['parallel']} parallel strings"
        })

        # Mounting rails (assume 1 rail per 2 panels, 1.5m each)
        rails = math.ceil(qty / 2) * 2
        items.append({
            'category': 'Mounting',
            'item': 'Mounting Rail',
            'spec': 'Aluminium, 1.5m, for PV panels',
            'qty': rails,
            'unit': 'm',
            'notes': 'Standard 1.5m sections'
        })
        # Roof clamps (4 per panel)
        clamps = qty * 4
        items.append({
            'category': 'Mounting',
            'item': 'Roof Clamps',
            'spec': 'Aluminium, for rail mounting',
            'qty': clamps,
            'unit': 'pcs',
            'notes': '4 per panel'
        })
        # Bolts and washers (assume 2 per clamp)
        bolts = clamps * 2
        items.append({
            'category': 'Mounting',
            'item': 'Stainless Bolts & Washers',
            'spec': 'M8x20, with spring washers',
            'qty': bolts,
            'unit': 'sets',
            'notes': '2 per clamp'
        })

    # ---- 2. Batteries ----
    if battery:
        batt = battery['battery']
        qty = battery['total_batteries']
        items.append({
            'category': 'Batteries',
            'item': f"{batt.manufacturer} {batt.model}",
            'spec': f"{batt.voltage}V, {batt.capacity_ah}Ah, {batt.chemistry}",
            'qty': qty,
            'unit': 'pcs',
            'notes': f"{battery['series']}S {battery['parallel']}P, usable {battery['usable_energy_kwh']:.1f} kWh"
        })
        # Battery interconnect cables (if multiple)
        if battery['total_batteries'] > 1:
            items.append({
                'category': 'Cables',
                'item': 'Battery Interconnect Cable',
                'spec': '35mm², red/black, with lugs',
                'qty': battery['total_batteries'],
                'unit': 'sets',
                'notes': 'One set per battery for series/parallel'
            })

    # ---- 3. Inverter ----
    if inverter:
        inv = inverter['inverter']
        qty = inverter['num_inverters']
        items.append({
            'category': 'Inverter',
            'item': f"{inv.manufacturer} {inv.model}",
            'spec': f"{inv.rated_power}W, {inv.battery_voltage}V input, {inv.ac_voltage}V AC output",
            'qty': qty,
            'unit': 'pcs',
            'notes': f"Surge: {inv.surge_power}W, Efficiency: {inv.efficiency}%"
        })

    # ---- 4. Charge Controller (if standalone) ----
    if controller and not controller.get('integrated') and controller.get('controller'):
        ctrl = controller['controller']
        items.append({
            'category': 'Charge Controller',
            'item': f"{ctrl.manufacturer} {ctrl.model}",
            'spec': f"{ctrl.rated_charge_current}A, {ctrl.max_pv_voltage}V max PV",
            'qty': 1,
            'unit': 'pcs',
            'notes': f"MPPT, efficiency {ctrl.efficiency}%"
        })

    # ---- 5. DC Cables (various sizes) ----
    # Panel to combiner: 6mm² (red & black)
    if array:
        cables_6mm = array['num_panels'] * 2  # positive + negative per panel
        items.append({
            'category': 'Cables',
            'item': 'Solar DC Cable 6mm²',
            'spec': 'Tinned copper, UV resistant, red & black',
            'qty': cables_6mm,
            'unit': 'm',
            'notes': f'Approx. 1.5m per panel (from panel to combiner)'
        })
        # Combiner to controller/inverter: 10mm²
        items.append({
            'category': 'Cables',
            'item': 'Solar DC Cable 10mm²',
            'spec': 'Tinned copper, UV resistant, red & black',
            'qty': 20,
            'unit': 'm',
            'notes': 'From combiner to controller/inverter'
        })
    # Controller to battery: 16mm² or larger
    items.append({
        'category': 'Cables',
        'item': 'DC Cable 16mm²',
        'spec': 'Copper, red & black, for battery connection',
        'qty': 10,
        'unit': 'm',
        'notes': 'Controller to battery bank'
    })
    # Battery to inverter: 35mm²
    items.append({
        'category': 'Cables',
        'item': 'DC Cable 35mm²',
        'spec': 'Copper, red & black, heavy duty',
        'qty': 10,
        'unit': 'm',
        'notes': 'Battery bank to inverter'
    })

    # ---- 6. AC Cables ----
    items.append({
        'category': 'Cables',
        'item': 'AC Cable 10mm² 3-core',
        'spec': 'Brown/Blue/Green-yellow, for inverter to DB',
        'qty': 15,
        'unit': 'm',
        'notes': 'Inverter to AC Distribution Board'
    })
    items.append({
        'category': 'Cables',
        'item': 'AC Cable 2.5mm² 3-core',
        'spec': 'Brown/Blue/Green-yellow, for load circuits',
        'qty': 30,
        'unit': 'm',
        'notes': 'From DB to loads'
    })

    # ---- 7. Earthing ----
    items.append({
        'category': 'Earthing',
        'item': 'Earth Rod',
        'spec': 'Copper-clad steel, 1.2m',
        'qty': 1,
        'unit': 'pcs',
        'notes': 'For grounding the system'
    })
    items.append({
        'category': 'Earthing',
        'item': 'Earthing Cable 16mm²',
        'spec': 'Green/yellow, stranded copper',
        'qty': 20,
        'unit': 'm',
        'notes': 'From rod to distribution point'
    })
    items.append({
        'category': 'Earthing',
        'item': 'Earthing Clamp & Lug',
        'spec': 'For earth rod to cable connection',
        'qty': 1,
        'unit': 'set',
        'notes': 'Includes clamp and lug'
    })

    # ---- 8. Protection Devices ----
    items.append({
        'category': 'Protection',
        'item': 'DC Isolator Switch',
        'spec': '2-pole, 1000V DC, rated 20A',
        'qty': 1,
        'unit': 'pcs',
        'notes': 'Between combiner and controller/inverter'
    })
    items.append({
        'category': 'Protection',
        'item': 'PV String Fuses',
        'spec': '10A, 1000V DC, gPV type',
        'qty': array['parallel'] if array else 1,
        'unit': 'pcs',
        'notes': 'One per string'
    })
    items.append({
        'category': 'Protection',
        'item': 'Battery Fuse',
        'spec': '50A, 250V DC, ANL type',
        'qty': 1,
        'unit': 'pcs',
        'notes': 'On positive battery cable'
    })
    items.append({
        'category': 'Protection',
        'item': 'Surge Protection Device (DC)',
        'spec': 'Type 2, 1000V DC, 40kA',
        'qty': 1,
        'unit': 'pcs',
        'notes': 'For PV array'
    })
    items.append({
        'category': 'Protection',
        'item': 'AC Main Breaker',
        'spec': '2-pole, 32A, C-curve',
        'qty': 1,
        'unit': 'pcs',
        'notes': 'In AC Distribution Board'
    })
    items.append({
        'category': 'Protection',
        'item': 'RCCB (Residual Current Breaker)',
        'spec': '2-pole, 30mA sensitivity, 32A',
        'qty': 1,
        'unit': 'pcs',
        'notes': 'In AC Distribution Board'
    })
    items.append({
        'category': 'Protection',
        'item': 'AC Surge Protection Device',
        'spec': 'Type 2, 3-pole, 40kA',
        'qty': 1,
        'unit': 'pcs',
        'notes': 'In AC DB'
    })

    # ---- 9. Enclosures & Boxes ----
    items.append({
        'category': 'Enclosures',
        'item': 'PV Combiner Box',
        'spec': 'IP65, with fuse holders and busbars',
        'qty': 1,
        'unit': 'pcs',
        'notes': f'For {array["parallel"] if array else 1} strings'
    })
    items.append({
        'category': 'Enclosures',
        'item': 'AC Distribution Board',
        'spec': 'IP40, 4-way, with DIN rail',
        'qty': 1,
        'unit': 'pcs',
        'notes': 'For circuit breakers and RCD'
    })

    # ---- 10. Connectors & Hardware ----
    items.append({
        'category': 'Connectors',
        'item': 'MC4 Connector Sets',
        'spec': 'Male & female, for PV cables',
        'qty': array['num_panels'] * 2 if array else 10,
        'unit': 'sets',
        'notes': '2 sets per panel (positive & negative)'
    })
    items.append({
        'category': 'Hardware',
        'item': 'Cable Trunking',
        'spec': 'PVC, 40x40mm, with cover',
        'qty': 20,
        'unit': 'm',
        'notes': 'For DC and AC cables'
    })
    items.append({
        'category': 'Hardware',
        'item': 'Conduit Pipe',
        'spec': 'PVC, 25mm diameter',
        'qty': 15,
        'unit': 'm',
        'notes': 'For cable protection'
    })
    items.append({
        'category': 'Hardware',
        'item': 'Cable Ties',
        'spec': 'Nylon, 300mm, black',
        'qty': 100,
        'unit': 'pcs',
        'notes': 'For bundling cables'
    })
    items.append({
        'category': 'Hardware',
        'item': 'Cable Lugs',
        'spec': 'Copper, for 10mm², 16mm², 35mm²',
        'qty': 30,
        'unit': 'sets',
        'notes': 'Assorted sizes for terminations'
    })
    items.append({
        'category': 'Labels',
        'item': 'Cable Labels',
        'spec': 'Self-adhesive, for identification',
        'qty': 50,
        'unit': 'pcs',
        'notes': 'For marking cables and components'
    })
    items.append({
        'category': 'Signage',
        'item': 'Warning Sign',
        'spec': '"Solar PV System – High Voltage"',
        'qty': 2,
        'unit': 'pcs',
        'notes': 'For DC isolator and inverter locations'
    })

    # Sort by category
    sorted_items = sorted(items, key=lambda x: x['category'])

    return render_template('bom.html', project=project, items=sorted_items)