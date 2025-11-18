document.addEventListener("DOMContentLoaded", () => {
    // Sidebar toggle
    const sidebar = document.getElementById("sidebar");
    const main = document.getElementById("main");
    const toggle = document.getElementById("menuToggle");

    toggle.addEventListener("click", () => {
        sidebar.classList.toggle("collapsed");
        main.classList.toggle("shrink");
    });

    // ---------------- PIE CHART ----------------
    const canvas = document.getElementById('expiryPieChart');
    if (!canvas) return;

    const ctx = canvas.getContext('2d');

    // Get data from data-* attributes safely
    const groceryExp = parseInt(canvas.dataset.groceries) || 0;
    const medicineExp = parseInt(canvas.dataset.medicines) || 0;
    const applianceExp = parseInt(canvas.dataset.appliances) || 0;

    new Chart(ctx, {
        type: 'pie',
        data: {
            labels: ['Groceries', 'Medicines', 'Appliances'],
            datasets: [{
                label: 'Expiring Tomorrow',
                data: [groceryExp, medicineExp, applianceExp],
                backgroundColor: [
                    'rgba(155, 107, 255, 0.7)',
                    'rgba(99, 191, 255, 0.7)',
                    'rgba(255, 99, 132, 0.7)'
                ],
                borderColor: [
                    'rgba(155, 107, 255, 1)',
                    'rgba(99, 191, 255, 1)',
                    'rgba(255, 99, 132, 1)'
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                title: {
                    display: true,
                    text: 'Items Expiring Tomorrow',
                    font: { size: 16, weight: 'bold' },
                    color: '#e6e6e6'
                },
                legend: {
                    labels: { color: '#e6e6e6' }
                }
            }
        }
    });
});
