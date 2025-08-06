const dailyPostsData = JSON.parse(document.getElementById('daily-posts').textContent);

let rawDates = [];
let twitterPosts = [];
let instagramPosts = [];

if (dailyPostsData.twitter) {
    rawDates = Object.keys(dailyPostsData.twitter).sort((a, b) => new Date(a) - new Date(b));
    twitterPosts = rawDates.map(date => dailyPostsData.twitter[date]);
}

if (dailyPostsData.instagram) {
    if (rawDates.length === 0) {
        rawDates = Object.keys(dailyPostsData.instagram).sort((a, b) => new Date(a) - new Date(b));
    }
    instagramPosts = rawDates.map(date => dailyPostsData.instagram[date]);
}

const dateFormat = rawDates.length >= 366 ? 'monthYear' : 'fullDate';

function formatDate(dateString, formatType) {
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    const dateParts = dateString.split('-');
    const year = parseInt(dateParts[2], 10);
    const month = parseInt(dateParts[0], 10);
    const day = parseInt(dateParts[1], 10);

    if (formatType === 'monthYear') {
        return `${months[month - 1]} ${year}`;
    } else {
        return `${months[month - 1]} ${day}, ${year}`;
    }
}

const dates = rawDates.map(dateString => formatDate(dateString, dateFormat));

const datasets = [];
if (dailyPostsData.twitter) {
    datasets.push({
        label: 'X',
        borderColor: '#00acee',
        borderWidth: 1,
        fill: false,
        data: twitterPosts,
    });
}
if (dailyPostsData.instagram) {
    datasets.push({
        label: 'Instagram',
        borderColor: '#C13584',
        borderWidth: 1,
        fill: false,
        data: instagramPosts,
    });
}

const data = {
    labels: dates,
    datasets: datasets
};

const config = {
    type: 'line',
    data: data,
    options: {
        scales: {
            y: {
                beginAtZero: true,
                title: {
                    display: true,
                    text: 'Posts'
                },
                ticks: {
                    stepSize: 1,
                    callback: function(value) {
                        if (value % 1 === 0) {
                            return value;
                        }
                    }
                }
            },
            x: {
                title: {
                    display: true,
                    text: 'Date'
                }
            }
        }
    }
};

const dailyPostChart = new Chart(
    document.getElementById('daily-post-chart'),
    config
);
