function trackCommitteePlatform(platform) {
    const parameter = platform.target.getAttribute('data_value');
    gtag('event', 'committee_platform_selection', {
        'event_category': 'Committee Platform Selection',
        'event_label': parameter
    });
}

const buttonIds = ['allButton', 'twitterButton', 'instagramButton', 'facebookButton'];

buttonIds.forEach(id => {
    const button = document.getElementById(id);
    if (button) {
        button.addEventListener('click', trackCommitteePlatform);
    }
})