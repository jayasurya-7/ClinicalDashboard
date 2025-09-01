let chartDataPoints = []; // Array to store date and session duration points
const sessionCharts= document.getElementById("session-charts-container");
   
const mechanismChart= document.querySelector(".mechChart");
export function devChart(hospitalID) {

       
        fetch(`/chart-data/${hospitalID}`)
            .then(response => response.json())
            .then(chartData => {
                console.log("Fetched Chart Data:", chartData); // Debug fetched data
    
                // Populate chartDataPoints array
                chartDataPoints = chartData.datasets[1].data.map(point => ({
                    date: point.x,
                    sessionDuration: point.y,
                }));
                console.log("Chart Data Points Array:", chartDataPoints); // Debug array content
    
                // Modify the dataset to include all points, but set pointRadius to 0 for sessionDuration 0
                const updatedDatasets = chartData.datasets.map(dataset => {
                    if (dataset.label === "Session Bubble") {
                        return {
                            ...dataset,
                            data: dataset.data.map(point => ({
                                ...point,
                                // Set point radius to 0 if sessionDuration is 0
                                r: point.y > 0 ? 10 : 0,
                            })),
                        };
                    }
                    return dataset;
                });
    
            const ctx = document.getElementById('devChart').getContext('2d');
            const gradient = ctx.createLinearGradient(0, 0, 0, 400);
            gradient.addColorStop(0, "rgba(0, 0, 128, 0.2)");
            gradient.addColorStop(1, "rgba(0, 0, 128, 0.6)");
  
            // Update chart_data with the gradient
            chartData.datasets[0].backgroundColor = gradient;
                window.devChart = new Chart(ctx, {
                    type: 'scatter',
                    data: {
                        labels: chartData.labels,
                        datasets: updatedDatasets, // Use the modified dataset
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        scales: {
                            x: {
                                type: 'category',
                                title: { display: false, text: 'Date' },
                                
                            },
                            y: {
                                title: { display: true, text: 'Session Duration' },
                                min: -0.6,
                                max: 180,
                                grid: {
                                    display: false,
                                  },
                            },
                        },
                        plugins: {
                            title: {
                              display: true,
                              text: " Device used or not and its Usage Duration",
                              position: "top", // Add a title for the chart
                              font: {
                                size: 18,
                              },
                            },
                          
                            legend: {
                              display: false,
                            },
                            
                          },
                        onClick: function (event, activeElements) {
                            if (activeElements.length > 0) {
                                const activePoint = activeElements[0];
                                const index = activePoint.index; // Index of the clicked point in the dataset
                                   mechanismChart.style.display = "block";
                                    sessionCharts.style.display="flex"
                                if (index >= 0 && index < chartDataPoints.length) {
                                    const clickedData = chartDataPoints[index]; // Reference the chartDataPoints array
                                    console.log("Clicked Data Point:", clickedData);
    
                                    // Extract the date and session duration
                                    const clickedDate = clickedData.date;
                                    const sessionDuration = clickedData.sessionDuration;
                                    const dateParts = clickedDate.split('-'); // Assuming format is yyyy-mm-dd
                                    const formattedDate = `${dateParts[2]}-${dateParts[1]}-${dateParts[0]}`;
                                    scrollToDetails();
                                    console.log("Formatted Clicked Date:", formattedDate); 
    
                                    // Fetch mechanism data or take other actions
                                    fetchMechanismData(hospitalID, formattedDate);
                                  
                                    
                                } else {
                                    console.error("Index out of bounds or invalid:", index);
                                }
                            } else {
                                console.error("No active element clicked.");
                            }
                        }
                    },
                });
            })
            .catch(error => console.error('Error fetching chart data:', error));
    }
  
    function scrollToDetails() {
        const target = document.getElementById('detailsSection');
        if (target) {
            target.scrollIntoView({ behavior: 'smooth' });
        }
    }
    
    function fetchMechanismData(hospitalID, selectedDate) {
        fetch(`/fetch-mechanism-data/${hospitalID}/${selectedDate}`)
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    console.error('Error:', data.error);
                } else {
                    console.log(data);
                    displayBarChart(data);
                }
            })
            .catch(error => console.error('Error fetching mechanism data:', error));
    }
    
  
  function displayBarChart(data) {
    const ctx = document.getElementById('mechChartID').getContext('2d');
    if (window.mechChart) {
        window.mechChart.destroy();
    }
  
    const fixedColors = [
        "rgba(255, 99, 132, 0.7)",
        "rgba(255, 159, 64, 0.7)",
        "rgba(160, 32, 230, 0.7)",
        "rgba(75, 192, 192, 0.7)",
        "rgba(75, 112, 192, 0.7)",
        "rgba(175, 192, 192, 0.7)",
    ];
  
    // Custom plugin to draw vertical lines
    const verticalLinePlugin = {
        id: 'thresholdLines',
        afterDraw: (chart) => {
            const ctx = chart.ctx;
            const yScale = chart.scales.y;
            const xScale = chart.scales.x;
            const { lines } = data;
  
            // Draw a line for each threshold
            lines.forEach((threshold, index) => {
                const x = xScale.getPixelForValue(index); // Get X position of the bar
                const y = yScale.getPixelForValue(threshold); // Get Y position of the threshold
  
                ctx.save();
                ctx.beginPath();
                ctx.moveTo(x, y); // Start at the threshold position
                ctx.lineTo(x, yScale.bottom); // Extend down to the bottom
                ctx.strokeStyle = 'rgba(0, 0, 0, 0.8)'; // Black line
                ctx.lineWidth = 1.5;
                ctx.setLineDash([5, 5]); // Dashed line
                ctx.stroke();
                ctx.restore();
            });
        },
    };

    const horizontalThresholdPlugin = {
        id: 'horizontalThresholdLines',
        afterDatasetsDraw: (chart) => {
            const ctx = chart.ctx;
            const yScale = chart.scales.y;
            const meta = chart.getDatasetMeta(0);

            data.lines.forEach((threshold, index) => {
                if (index >= meta.data.length) return;

                const bar = meta.data[index];
                const y = yScale.getPixelForValue(threshold);
                const barCenterX = bar.x;
                const barWidth = bar.width || 20;

                const leftX = barCenterX - barWidth / 2 + 2;
                const rightX = barCenterX + barWidth / 2 - 2;

                ctx.save();
                ctx.beginPath();
                ctx.moveTo(leftX, y);
                ctx.lineTo(rightX, y);
                ctx.strokeStyle = 'rgba(0, 0, 0, 0.8)';
                ctx.lineWidth = 1.5;
                // ctx.setLineDash([4, 3]);
                ctx.stroke();
                ctx.restore();
            });
        }
    };

  
    window.mechChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.mechanisms,
            datasets: [
                {
                    label: 'Game Duration',
                    data: data.durations.map(duration => parseFloat(duration.toFixed(3))),
                    backgroundColor: fixedColors,
                },
            ]
        },
        plugins: [ChartDataLabels, horizontalThresholdPlugin],
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 31,
                    title: {
                        display: true,
                        text: 'Duration (mins)'
                    },
                    grid: {
                        display: false,
                    }
                },
                x: {
                    grid: {
                        display: false,
                    }
                },
            },
            plugins: {
                title: {
                    display: true,
                    text: "Total Days Usage Duration",
                    position: "top",
                    font: {
                        size: 18,
                    },
                },
                datalabels: {
                    display: function (context) {
                        return context.dataset.data[context.dataIndex] !== 0;
                    },
                    color: "black",
                    font: {
                        weight: "bold",
                        size: 10,
                    },
                    anchor: "middle",
                    align: "start",
                    borderRadius: 4,
                    borderWidth: 1,
                    borderColor: "rgb(75, 192, 192)",
                    backgroundColor: "rgb(91, 236, 241)",
                },
                legend: {
                    display: false,
                },
                tooltip: {
                    callbacks: {
                        label: function (context) {
                            var label = context.dataset.label || "";
                            if (context.parsed.y !== null) {
                                label += ": " + context.parsed.y;
                            }
                            return label;
                        },
                    },
                },
            }
        }
    });
  }
  
  
  