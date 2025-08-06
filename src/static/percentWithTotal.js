function parseData(dataId, platform) {
    const data = JSON.parse(document.getElementById(dataId).textContent);
    return data
        .map(item => {
            let date = new Date(item.date);
            return {
                rawDate: date,
                formattedDate: date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
                y: item.percent_change
            };
        })
        .sort((a, b) => a.rawDate - b.rawDate)
        .map(item => ({ x: item.formattedDate, y: item.y }));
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

const totalData = parseData('total-change-data', 'total');
const twitterData = parseData('twitter-change-data', 'twitter');
const instagramData = parseData('instagram-change-data', 'instagram');
const facebookData = parseData('facebook-change-data', 'facebook');

const ctx = document.getElementById('followerChangeChart').getContext('2d');
const followerChangeChart = new Chart(ctx, {
  type: 'line',
  data: {
    datasets: [{
      label: 'Total Change',
      data: totalData,
      borderColor: getPlatformColor('total'),
      fill: false
    }, {
      label: 'X Change',
      data: twitterData,
      borderColor: getPlatformColor('twitter'),
      fill: false
    }, {
      label: 'Instagram Change',
      data: instagramData,
      borderColor: getPlatformColor('instagram'),
      fill: false
    }, {
      label: 'Facebook Change',
      data: facebookData,
      borderColor: getPlatformColor('facebook'),
      fill: false
    }]
  },
  options: {
    scales: {
      x: { 
        type: 'category',
        title: {
          display: true,
          text: 'Date'
        }
      },
      y: { 
        beginAtZero: true,
        title: {
            display: true,
            text: 'Percent Change'
        },
        ticks: {
            callback: function(value) {
                return value + '%';
            }
        }
      }
    }
  }
});
