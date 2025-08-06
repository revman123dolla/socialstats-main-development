function initializeChart(growthData, dataType, chartId) {
    let ctx = document.getElementById(chartId).getContext('2d');
    let dataPrefix = dataType === 'followers' ? 'followers_' : 'media_';

    let excludedKeys = [365, 180, 90, 60];

    let sortedKeys = Object.keys(growthData[0])
                           .filter(key => key.startsWith(dataPrefix))
                           .map(key => key.replace(dataPrefix, ''))
                           .map(Number)
                           .filter(key => !excludedKeys.includes(key))
                           .sort((a, b) => b - a);

    let yAxisTitle = dataType === 'followers' ? 'Followers' : 'Number of Posts';

    let chartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: sortedKeys.map(key => key.toString()),            
            datasets: growthData
                .filter(platformData => !(dataType === 'followers' && platformData.service_name === 'facebook'))
                .map(platformData => ({
                    label: platformData.service_name.charAt(0).toUpperCase() + platformData.service_name.slice(1),
                    data: sortedKeys.map(days => platformData[dataPrefix + days]),
                    borderColor: getPlatformColor(platformData.service_name),
                    borderWidth: 1,
                    fill: false,
            }))
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Days Ago'
                    }
                },
                y: {
                    display: true,
                    title: {
                        display: true,
                        text: yAxisTitle
                    }
                }
            }
        }
    });

    return chartInstance;
}

function getPlatformColor(platform) {
    switch (platform) {
        case 'twitter':
            return '#00acee';
        case 'instagram':
            return '#C13584';
        case 'facebook':
            return '#3b5998';
        default:
            return '#000000';
    }
}

document.addEventListener('DOMContentLoaded', function() {
    let growthJSONData = JSON.parse(document.getElementById('growth-data').textContent);
    
    initializeChart(growthJSONData, 'media', 'media-chart');
});
