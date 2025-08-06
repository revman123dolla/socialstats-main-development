function trackOfficePlatform(platform) {
    const parameter = platform.target.getAttribute('data_value');
    gtag('event', 'office_platform_selection', {
        'event_category': 'Office Platform Selection',
        'event_label': parameter
    });
}

const buttonIds = ['allButton', 'twitterButton', 'instagramButton', 'facebookButton'];

buttonIds.forEach(id => {
    const button = document.getElementById(id);
    if (button) {
        button.addEventListener('click', trackOfficePlatform);
    }
})