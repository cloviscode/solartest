// Initialize charts for house load
function initCharts(dayEnergy, nightEnergy, roomData, monthlyData) {
    const ctx1 = document.getElementById('dayNightChart').getContext('2d');
    new Chart(ctx1, {
        type: 'bar',
        data: {
            labels: ['Day', 'Night'],
            datasets: [{
                label: 'Energy (kWh)',
                data: [dayEnergy, nightEnergy],
                backgroundColor: ['#ffc107', '#0d6efd']
            }]
        },
        options: { responsive: true }
    });

    const ctx2 = document.getElementById('roomChart').getContext('2d');
    new Chart(ctx2, {
        type: 'doughnut',
        data: {
            labels: Object.keys(roomData),
            datasets: [{
                data: Object.values(roomData),
                backgroundColor: ['#dc3545', '#198754', '#ffc107', '#0d6efd', '#6f42c1', '#fd7e14']
            }]
        }
    });
}

// Function to update charts dynamically
function updateCharts(loadData) {
    // destroy and recreate or update data
}