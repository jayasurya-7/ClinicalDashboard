   let  usageChart;
   // Function to render the pie chart
   export function renderPieChart(usedDays, remainingDays) {
        const ctx = document.getElementById('usageChart').getContext('2d');

        const data = {
            labels: ['Used Days', 'Remaining Days'],
            datasets: [{
                data: [usedDays, remainingDays],
                backgroundColor: ['#81c3d7', '#3a7ca5'],
                hoverBackgroundColor: ['#118ab2', '#16425b'],
            }]
        };

        const options = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position:"bottom",
                    labels:{
                        color:"white"
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function (tooltipItem) {
                            return tooltipItem.raw + ' days';
                        }
                    }
                }
            }
        };

        // Create a new chart instance and assign it to the global variable
        usageChart = new Chart(ctx, {
            type: 'pie',
            data: data,
            options: options
        });
        return usageChart;
    }
    // Function to destroy the chart if it exists
      export function destroyChart() {
        if (usageChart) {
            usageChart.destroy(); // Destroy the existing chart
            window.devChart.destroy();
            usageChart = null; 
            window.devChart=null;
        }
    }
    