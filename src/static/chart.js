let twitterChartInstance, instagramChartInstance, facebookChartInstance;

function twitterSelect() {
    document.querySelector('.twitterChartDiv').style.display = 'block';
    document.querySelector('.instagramChartDiv').style.display = 'none';
    document.querySelector('.facebookChartDiv').style.display = 'none';

    document.getElementById('twitterButton').classList.add('active');
    document.getElementById('instagramButton').classList.remove('active');
    document.getElementById('facebookButton').classList.remove('active');
}

function instagramSelect() {
    document.querySelector('.twitterChartDiv').style.display = 'none';
    document.querySelector('.instagramChartDiv').style.display = 'block';
    document.querySelector('.facebookChartDiv').style.display = 'none';

    document.getElementById('twitterButton').classList.remove('active');
    document.getElementById('instagramButton').classList.add('active');
    document.getElementById('facebookButton').classList.remove('active');
}

function facebookSelect() {
    document.querySelector('.twitterChartDiv').style.display = 'none';
    document.querySelector('.instagramChartDiv').style.display = 'none';
    document.querySelector('.facebookChartDiv').style.display = 'block';

    document.getElementById('twitterButton').classList.remove('active');
    document.getElementById('instagramButton').classList.remove('active');
    document.getElementById('facebookButton').classList.add('active');
}

function initializeCharts(twitterData, instagramData, facebookData) {
    setupTwitterChart(twitterData);
    setupInstagramChart(instagramData);
    setupFacebookChart(facebookData);
}

function reinitializeChartsOnResize() {
    let twitterJSONData = getTwitterData();
    let instagramJSONData = getInstagramData();
    let facebookJSONData = getFacebookData();

    initializeCharts(twitterJSONData, instagramJSONData, facebookJSONData);
}

function setupTwitterChart(twitterData) {
    if (twitterChartInstance) {
        twitterChartInstance.destroy();
    }
    twitterData.sort((a, b) => new Date(a.data_date) - new Date(b.data_date));

    let ctxTwitter = document.getElementById('twitterChart').getContext('2d');
    twitterChartInstance = new Chart(ctxTwitter, {
        type: 'line',
        data: {
            labels: twitterData.map(entry => {
                let date = new Date(entry.data_date);
                date.setDate(date.getDate() + 1);
                return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
            }),
            datasets: [{
                label: 'X Followers',
                data: twitterData.map(entry => entry.followers),
                borderColor: '#00acee',
                borderWidth: 1,
                fill: false,
            }]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Date'
                    }
                },
                y: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Followers'
                    }
                }
            }
        }
    });
}

function setupInstagramChart(instagramData) {
    if (instagramChartInstance) {
        instagramChartInstance.destroy();
    }
    instagramData.sort((a, b) => new Date(a.data_date) - new Date(b.data_date));

    let ctxInstagram = document.getElementById('instagramChart').getContext('2d');
    instagramChartInstance = new Chart(ctxInstagram, {
        type: 'line',
        data: {
            labels: instagramData.map(entry => {
                let date = new Date(entry.data_date);
                date.setDate(date.getDate() + 1);
                return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
            }),
            datasets: [{
                label: 'Instagram Followers',
                data: instagramData.map(entry => entry.followers),
                borderColor: '#C13584',
                borderWidth: 1,
                fill: false
            }]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Date'
                    }
                },
                y: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Followers'
                    }
                }
            }
        }
    });
}

function setupFacebookChart(facebookData) {
    if (facebookChartInstance) {
        facebookChartInstance.destroy();
    }
    facebookData.sort((a, b) => new Date(a.data_date) - new Date(b.data_date));

    let ctxFacebook = document.getElementById('facebookChart').getContext('2d');
    facebookChartInstance = new Chart(ctxFacebook, {
        type: 'line',
        data: {
            labels: facebookData.map(entry => {
                let date = new Date(entry.data_date);
                date.setDate(date.getDate() + 1);
                return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
            }),
            datasets: [{
                label: 'Facebook Likes',
                data: facebookData.map(entry => entry.followers),
                borderColor: '#3b5998',
                borderWidth: 1,
                fill: false
            }]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Date'
                    }
                },
                y: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Likes'
                    }
                }
            }
        }
    });
}

document.addEventListener('DOMContentLoaded', function () {
    let twitterJSONData = getTwitterData();
    let instagramJSONData = getInstagramData();
    let facebookJSONData = getFacebookData();

    initializeCharts(twitterJSONData, instagramJSONData, facebookJSONData);

    if (twitterJSONData.length > 0) {
        twitterSelect();
    } else if (instagramJSONData.length > 0) {
        instagramSelect();
    } else {
        facebookSelect();
    }
});


function getTwitterData() {
    return JSON.parse(document.getElementById('twitter-data').textContent);
}

function getInstagramData() {
    return JSON.parse(document.getElementById('instagram-data').textContent);
}

function getFacebookData() {
    return JSON.parse(document.getElementById('facebook-data').textContent);
}

window.addEventListener('resize', function() {
    clearTimeout(window.resizedFinished);
    window.resizedFinished = setTimeout(reinitializeChartsOnResize, 250);
});