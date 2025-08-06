// Combined separate socials functions into one for simplicity ; will make it easier if additional platforms added

function changeButtonStyle(buttonId) {
    document.getElementById('twitterButton').className = 'btn btn-secondary';
    document.getElementById('instagramButton').className = 'btn btn-secondary';
    document.getElementById('facebookButton').className = 'btn btn-secondary';
    document.getElementById(buttonId).className = 'btn btn-secondary active';
}

function changeGraphVisibility(twitterDisplay, instagramDisplay, facebookDisplay) {
    document.getElementsByClassName('twitterChartDiv')[0].style.display = twitterDisplay;
    document.getElementsByClassName('instagramChartDiv')[0].style.display = instagramDisplay;
    document.getElementsByClassName('facebookChartDiv')[0].style.display = facebookDisplay;
}

function twitterSelect() {
    changeButtonStyle('twitterButton');
    changeGraphVisibility("block", "none", "none");
    if (typeof setupTwitterChart === "function") setupTwitterChart(getTwitterData());
}

function instagramSelect() {
    changeButtonStyle('instagramButton');
    changeGraphVisibility("none", "block", "none");
    if (typeof setupInstagramChart === "function") setupInstagramChart(getInstagramData());
}

function facebookSelect() {
    changeButtonStyle('facebookButton');
    changeGraphVisibility("none", "none", "block");
    if (typeof setupFacebookChart === "function") setupFacebookChart(getFacebookData());
}
