function showPopup(popupId) {
    document.getElementById(popupId).style.display = 'block';
    document.getElementById('overlay').style.display = 'block';
}

function hidePopup(popupId) {
    if (popupId) {
        document.getElementById(popupId).style.display = 'none';
        document.getElementById('overlay').style.display = 'none';
    } else {
        document.getElementById('popup-engagement').style.display = 'none';
        document.getElementById('popup-talking').style.display = 'none';
        document.getElementById('popup-handle').style.display = 'none';
    }
    document.getElementById('overlay').style.display = 'none';
}
