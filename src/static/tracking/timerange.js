document.addEventListener('DOMContentLoaded', function() {
    function trackTimeFrame(timeFrame) {
        gtag('event', 'select_time_frame', {
            'event_category': 'Time Frame Selector',
            'event_label': timeFrame
        });
    }

    document.querySelectorAll('.dropdown-item.time-value').forEach(function(element) {
        element.addEventListener('click', function(event) {
            event.preventDefault();
            const timeFrame = element.getAttribute('data-time-frame');
            trackTimeFrame(timeFrame);
        });
    });
});
