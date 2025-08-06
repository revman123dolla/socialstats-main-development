function parseData(dataId, platform) {
    const data = JSON.parse(document.getElementById(dataId).textContent);
    return data
        .map(item => {
            let date = new Date(item.date);
            let adjustedDate = new Date(date);
            adjustedDate.setDate(date.getDate() + 1);

            return {
                rawDate: adjustedDate,
                x: adjustedDate.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
                y: item.percent_change
            };
        })
        .sort((a, b) => a.rawDate - b.rawDate);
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

const twitterData = parseData('twitter-change-data', 'twitter');
const instagramData = parseData('instagram-change-data', 'instagram');
const facebookData = parseData('facebook-change-data', 'facebook');

const ctx = document.getElementById('followerChangeChart').getContext('2d');
const followerChangeChart = new Chart(ctx, {
  type: 'line',
  data: {
    datasets: [{
      label: 'X',
      data: twitterData,
      borderColor: getPlatformColor('twitter'),
      borderWidth: 1,
      fill: false
    }, {
      label: 'Instagram',
      data: instagramData,
      borderColor: getPlatformColor('instagram'),
      borderWidth: 1,
      fill: false
    }, {
      label: 'Facebook',
      data: facebookData,
      borderColor: getPlatformColor('facebook'),
      borderWidth: 1,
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
          precision: 2,
          callback: function(value) {
            return value + '%';
          }
        }
      }
    }
  }
});
