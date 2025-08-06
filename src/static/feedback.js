function toggleFeedbackPopup(display) {
    document.getElementById('feedback-popup').style.display = display ? "block" : "none";
}

function showFeedback() {
    toggleFeedbackPopup(true);
}

function closeFeedback() {
    toggleFeedbackPopup(false);
}

document.addEventListener('click', function(e) {
    const feedbackPopup = document.getElementById('feedback-popup');
    const feedbackBtn = document.querySelector('.feedback-btn');

    if (!feedbackPopup.contains(e.target) && !feedbackBtn.contains(e.target)) {
        closeFeedback();
    }
});

document.querySelector('.feedback-btn').addEventListener('click', function(e) {
    e.stopPropagation();
    showFeedback();
});


document.getElementById('watch-demo-btn').addEventListener('click', function() {
    document.getElementById('feedback-content-wrapper').style.display = 'none';

    document.getElementById('video-overlay').style.display = 'block';
    document.getElementById('video-popup').style.display = 'block';

    var videoIframe = document.getElementById('demo-video');
    var videoSrc = videoIframe.src;

    if (!videoSrc.includes("autoplay=1")) {
        videoIframe.src = videoSrc + (videoSrc.includes("?") ? "&" : "?") + "autoplay=1";
    }
});

document.getElementById('close-video-btn').addEventListener('click', function() {
    closeVideoPopup();
});

document.getElementById('video-overlay').addEventListener('click', function() {
    closeVideoPopup();
});

function closeVideoPopup() {
    document.getElementById('video-overlay').style.display = 'none';
    document.getElementById('video-popup').style.display = 'none';

    var videoIframe = document.getElementById('demo-video');
    videoIframe.src = videoIframe.src.replace("autoplay=1", ""); // Stop the video playback

    document.getElementById('feedback-content-wrapper').style.display = 'block';
}
