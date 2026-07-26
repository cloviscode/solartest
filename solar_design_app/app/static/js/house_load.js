document.addEventListener('DOMContentLoaded', () => {
    const appRoot = document.getElementById('house-load-app');
    if (!appRoot) return;

    const projectId = appRoot.dataset.projectId;
    const form = document.getElementById('appliance-form');
    const tableBody = document.querySelector('#appliance-table tbody');
    const loadSummary = document.getElementById('load-summary');

    const renderLoadSummary = (load) => {
        if (!load) {
            loadSummary.innerHTML = '<p>No load data available.</p>';
            return;
        }
        loadSummary.innerHTML = `
            <p>Total Connected: ${load.total_connected_load.toFixed(2)} W</p>
            <p>Running Load: ${load.running_load.toFixed(2)} W</p>
            <p>Peak Load: ${load.peak_load.toFixed(2)} W</p>
            <p>Day Energy: ${load.day_energy_kwh.toFixed(2)} kWh</p>
            <p>Night Energy: ${load.night_energy_kwh.toFixed(2)} kWh</p>
            <p>Total Daily: ${load.total_energy_kwh.toFixed(2)} kWh</p>
            <p>Monthly: ${load.monthly_kwh.toFixed(2)} kWh</p>
            <p>Annual: ${load.annual_kwh.toFixed(2)} kWh</p>
        `;
    };

    const showAlert = (message, type = 'success', timeout = 4000) => {
        const alerts = document.getElementById('alerts');
        if (!alerts) return;
        const div = document.createElement('div');
        div.className = `alert alert-${type} alert-dismissible fade show`;
        div.role = 'alert';
        div.innerHTML = `${message} <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>`;
        alerts.appendChild(div);
        setTimeout(() => { try { div.classList.remove('show'); div.classList.add('hide'); div.remove(); } catch(e){} }, timeout);
    };

    const createRow = (appliance) => {
        const tr = document.createElement('tr');
        tr.dataset.id = appliance.id;
        tr.innerHTML = `
            <td>${appliance.room_name || ''}</td>
            <td>${appliance.name}</td>
            <td>${appliance.quantity}</td>
            <td>${appliance.power_watts}</td>
            <td>${appliance.surge_watts}</td>
            <td>${appliance.hours_day}</td>
            <td>${appliance.hours_night}</td>
            <td>${appliance.priority}</td>
            <td><button type="button" class="btn btn-danger btn-sm delete-app">Delete</button></td>
        `;
        return tr;
    };

    const addRow = (appliance) => {
        tableBody.appendChild(createRow(appliance));
    };

    const deleteRow = (id) => {
        const row = tableBody.querySelector(`tr[data-id='${id}']`);
        if (row) row.remove();
    };

    form?.addEventListener('submit', async (event) => {
        event.preventDefault();

        const name = document.getElementById('app-name').value.trim();
        const quantity = Number(document.getElementById('app-qty').value) || 1;
        const power_watts = Number(document.getElementById('app-power').value) || 0;
        const surge_watts = Number(document.getElementById('app-surge').value) || 0;
        const hours_day = Number(document.getElementById('app-hours-day').value) || 0;
        const hours_night = Number(document.getElementById('app-hours-night').value) || 0;
        const room_id = document.getElementById('app-room').value || null;
        const priority = document.getElementById('app-priority').value;

        if (!name || !power_watts) {
            alert('Appliance name and wattage are required.');
            return;
        }

        const response = await fetch(`/project/${projectId}/load/appliance/add`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name,
                quantity,
                power_watts,
                surge_watts,
                hours_day,
                hours_night,
                room_id,
                priority
            })
        });

        const data = await response.json();
        if (!response.ok || !data.success) {
            alert(data.error || 'Unable to add appliance.');
            return;
        }

        addRow({
            id: data.appliance.id,
            room_name: data.appliance.room_name,
            name,
            quantity,
            power_watts,
            surge_watts,
            hours_day,
            hours_night,
            priority,
            created_at: data.appliance.created_at
        });
        renderLoadSummary(data.load);
        showAlert(`Added "${name}" at ${new Date(data.appliance.created_at).toLocaleString()}`);
        form.reset();
        document.getElementById('app-qty').value = 1;
    });

    tableBody?.addEventListener('click', async (event) => {
        if (!event.target.matches('.delete-app')) return;
        const row = event.target.closest('tr');
        const appId = row?.dataset.id;
        if (!appId || !confirm('Delete this appliance?')) return;

        const response = await fetch(`/project/${projectId}/load/appliance/${appId}`, {
            method: 'DELETE'
        });
        const data = await response.json();
        if (!response.ok || !data.success) {
            alert(data.error || 'Unable to delete appliance.');
            return;
        }

        deleteRow(appId);
        renderLoadSummary(data.load);
    });
});
