document.addEventListener('DOMContentLoaded', function () {
    var currentPageUrl = window.location.pathname;
    var dashboardUrls = ['/', '/adminview', '/view'];
  
    if (dashboardUrls.includes(currentPageUrl)) {
      document.getElementById('dashboard-link').classList.add('bold-link');
    } else if (currentPageUrl.startsWith("/rankings")) {
      document.getElementById('rankings-link').classList.add('bold-link');
    }
  });
  