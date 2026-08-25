/**
 * CitizenFix Officer Analytics Chart.js Script
 */

document.addEventListener('DOMContentLoaded', function () {
    if (!window.ANALYTICS_DATA) return;

    const data = window.ANALYTICS_DATA;

    // ----------------------------------------------------------------------
    // 1. Complaints by Category (Doughnut Chart)
    // ----------------------------------------------------------------------
    const categoryCtx = document.getElementById('categoryChart');
    if (categoryCtx) {
        const catLabels = Object.keys(data.categoryCounts);
        const catValues = Object.values(data.categoryCounts);

        new Chart(categoryCtx, {
            type: 'doughnut',
            data: {
                labels: catLabels,
                datasets: [{
                    data: catValues,
                    backgroundColor: [
                        '#ef4444', // Pothole - Red
                        '#f59e0b', // Garbage - Yellow
                        '#06b6d4', // Water Leak - Cyan
                        '#3b82f6', // Broken Streetlight - Blue
                        '#8b5cf6', // Stray Animal - Purple
                        '#64748b'  // Other - Slate
                    ],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            font: { family: 'Inter', size: 12 },
                            usePointStyle: true,
                            padding: 16
                        }
                    }
                }
            }
        });
    }

    // ----------------------------------------------------------------------
    // 2. Complaints by Status (Bar Chart)
    // ----------------------------------------------------------------------
    const statusCtx = document.getElementById('statusChart');
    if (statusCtx) {
        const statusLabels = Object.keys(data.statusCounts);
        const statusValues = Object.values(data.statusCounts);

        new Chart(statusCtx, {
            type: 'bar',
            data: {
                labels: statusLabels,
                datasets: [{
                    label: 'Number of Tickets',
                    data: statusValues,
                    backgroundColor: [
                        '#f59e0b', // Pending - Yellow
                        '#06b6d4', // In Progress - Cyan
                        '#10b981', // Resolved - Green
                        '#ef4444'  // Rejected - Red
                    ],
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { precision: 0, font: { family: 'Inter' } }
                    },
                    x: {
                        ticks: { font: { family: 'Inter' } }
                    }
                }
            }
        });
    }

    // ----------------------------------------------------------------------
    // 3. Average Resolution Time per Category (Horizontal Bar Chart)
    // ----------------------------------------------------------------------
    const velocityCtx = document.getElementById('velocityChart');
    if (velocityCtx) {
        const velLabels = Object.keys(data.avgResolutionHours);
        const velValues = Object.values(data.avgResolutionHours);

        new Chart(velocityCtx, {
            type: 'bar',
            data: {
                labels: velLabels,
                datasets: [{
                    label: 'Avg Resolution Time (Hours)',
                    data: velValues,
                    backgroundColor: '#3b82f6',
                    borderRadius: 6
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: function (context) {
                                return `Avg Time: ${context.raw} hours`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Duration in Hours',
                            font: { family: 'Inter', weight: 'bold' }
                        }
                    }
                }
            }
        });
    }
});
