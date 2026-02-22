// RuralGuard AI - Charts Module

class ChartsManager {
    constructor() {
        this.charts = {};
    }

    createPieChart(canvasId, data) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        if (this.charts[canvasId]) {
            this.charts[canvasId].destroy();
        }

        const labels = data.map(item => item.animal_type || item.severity);
        const values = data.map(item => item.count);
        const colors = this.generateColors(data.length);

        this.charts[canvasId] = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: labels,
                datasets: [{
                    data: values,
                    backgroundColor: colors,
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            font: { size: 12 },
                            padding: 15
                        }
                    },
                    title: {
                        display: false
                    }
                }
            }
        });
    }

    createBarChart(canvasId, data, label) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        if (this.charts[canvasId]) {
            this.charts[canvasId].destroy();
        }

        const labels = data.map(item => item.date || item.hour || item.severity);
        const values = data.map(item => item.count);

        this.charts[canvasId] = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: label,
                    data: values,
                    backgroundColor: 'rgba(54, 162, 235, 0.6)',
                    borderColor: 'rgba(54, 162, 235, 1)',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            stepSize: 1
                        }
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    }

    createLineChart(canvasId, data, label) {
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        if (this.charts[canvasId]) {
            this.charts[canvasId].destroy();
        }

        const labels = data.map(item => item.date);
        const values = data.map(item => item.count);

        this.charts[canvasId] = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: label,
                    data: values,
                    borderColor: 'rgba(255, 99, 132, 1)',
                    backgroundColor: 'rgba(255, 99, 132, 0.2)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            stepSize: 1
                        }
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    }
                }
            }
        });
    }

    generateColors(count) {
        const colors = [
            'rgba(255, 99, 132, 0.8)',
            'rgba(54, 162, 235, 0.8)',
            'rgba(255, 206, 86, 0.8)',
            'rgba(75, 192, 192, 0.8)',
            'rgba(153, 102, 255, 0.8)',
            'rgba(255, 159, 64, 0.8)',
            'rgba(199, 199, 199, 0.8)',
            'rgba(83, 102, 255, 0.8)'
        ];
        
        return colors.slice(0, count);
    }

    async loadAnalytics() {
        try {
            const stats = await api.getAnalytics();
            
            // Animal distribution pie chart
            if (stats.by_animal && stats.by_animal.length > 0) {
                this.createPieChart('animalDistChart', stats.by_animal);
            }

            // Severity distribution pie chart
            if (stats.by_severity && stats.by_severity.length > 0) {
                this.createPieChart('severityChart', stats.by_severity);
            }

            // Alerts by day bar chart
            if (stats.by_day && stats.by_day.length > 0) {
                this.createBarChart('alertsByDayChart', stats.by_day, 'Alerts');
            }

            // Alerts by hour bar chart
            if (stats.by_hour && stats.by_hour.length > 0) {
                this.createBarChart('alertsByHourChart', stats.by_hour, 'Alerts');
            }

            // Trend line chart
            if (stats.by_day && stats.by_day.length > 0) {
                this.createLineChart('trendChart', stats.by_day, 'Intrusion Trend');
            }

            // Update total count
            const totalElement = document.getElementById('totalAlertsCount');
            if (totalElement) {
                totalElement.textContent = stats.total || 0;
            }

        } catch (error) {
            console.error('Failed to load analytics:', error);
        }
    }

    destroyAll() {
        Object.values(this.charts).forEach(chart => chart.destroy());
        this.charts = {};
    }
}

// Global instance
const chartsManager = new ChartsManager();
