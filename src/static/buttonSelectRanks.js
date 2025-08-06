$(function () {
    $('[data-toggle="tooltip"]').tooltip()
  })
  
function showTableBody(service) {
    const allServices = ['all', 'twitter', 'instagram', 'facebook'];

    allServices.forEach(svc => {
        const element = document.getElementById(svc);
        if (element) {
            element.style.display = 'none';
        }
    });

    const selectedServiceElement = document.getElementById(service);
    if (selectedServiceElement) {
        selectedServiceElement.style.display = 'table-row-group';
    }

    allServices.forEach(svc => {
        const bodyElement = document.getElementById(svc + '-body');
        if (bodyElement) {
            bodyElement.style.display = svc === service ? 'table-row-group' : 'none';
        }
    });
}


function changeButtonStyle(buttonId) {
    document.getElementById('allButton').className = 'btn btn-secondary';
    document.getElementById('twitterButton').className = 'btn btn-secondary';
    document.getElementById('instagramButton').className = 'btn btn-secondary';
    document.getElementById('facebookButton').className = 'btn btn-secondary';
    document.getElementById(buttonId).className = 'btn btn-secondary active';
}

function allSelect() {
    changeButtonStyle('allButton');
    showTableBody('all');
    fetchDataForService('all');
}

function instagramSelect() {
    changeButtonStyle('instagramButton');
    showTableBody('instagram');
    fetchDataForService('instagram');
}

function facebookSelect() {
    changeButtonStyle('facebookButton');
    showTableBody('facebook');
    fetchDataForService('facebook');
}

function twitterSelect() {
    changeButtonStyle('twitterButton');
    showTableBody('twitter')
    fetchDataForService('twitter');
}

function fetchDataForService(service) {
    fetch(`/get_top_users_by_service?service=${service}`)
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok ' + response.statusText);
            }
            return response.json();
        })
        .then(data => {
            updateTableWithNewData(service, data);
        })
        .catch(error => {
            console.error('There has been a problem with your fetch operation:', error);
        });
}

function getFollowersDisplay(followers, service, tooltip) {
    if (followers) {
        return followers.toLocaleString();
    } else {
        if (tooltip) {
            return `<a href="#" data-toggle="tooltip" data-placement="top" class="hidden-link" onclick="return false" title="Upgrade to ${service} Business account to start tracking this platform.">Absent</a>`;
        } else {
            return 'Absent';
        }
    }
}

const getFollowersOrAbsent = (followers, service, tooltip = false) => {
    $(function () {
        $('[data-toggle="tooltip"]').tooltip()
    });
    return getFollowersDisplay(followers, service, tooltip);
};
  
function getPartyIcon(partyAffiliation, type) {
    const affiliation = partyAffiliation.toLowerCase();
    let iconHtml = '';

    if (type === 'member') {
        if (affiliation === 'democrat') {
            iconHtml = '<img src="static/images/dem.svg" alt="Democratic Party" class="party-icon-small">';
        } else if (affiliation === 'republican') {
            iconHtml = '<img src="static/images/rep.svg" alt="Republican Party" class="party-icon-small">';
        } else {
            iconHtml = '<img src="static/images/inde.svg" alt="Independent Party" class="party-icon-small">';
        }    
    } else if (type === 'committee') {
        if (affiliation === 'majority') {
            iconHtml = '<img src="static/images/dem.svg" alt="Minority" class="party-icon-small">';
        } else if (affiliation === 'minority') {
            iconHtml = '<img src="static/images/rep.svg" alt="Majority" class="party-icon-small">';
        } 
    }
    
    return iconHtml;
}

function updateTableWithNewData(service, data) {
    const tableBodyId = service + '-body';
    const tableBody = document.getElementById(tableBodyId);
    const highlightClass = 'highlight-column';

    if (tableBody) {
        tableBody.innerHTML = '';

        data.forEach((entity, index) => {
            const row = document.createElement('tr');
            const highlightColumn = (columnService) => service === columnService ? highlightClass : '';

            const isMember = entity.member_id !== undefined;
            const avatarSrc = isMember ? entity.primary_avatar : "static/images/banner.png";
            const avatarAlt = isMember ? "Avatar" : "Committee Avatar";
            const nameDisplay = isMember ? `${entity.first_name} ${entity.last_name}` : entity.name;
            const detailLink = isMember ? entity.site_url : entity.url;
            const partyIconHtml = isMember ? getPartyIcon(entity.party_affiliation, 'member') : getPartyIcon(entity.committee_lead, 'committee');

            row.innerHTML = `
                <td class="text-center">${index + 1}</td>
                <td class="avatar-col">
                    <img src="${avatarSrc}" alt="${avatarAlt}" class="${isMember ? 'user-avatar' : 'committee-avatar'}">
                </td>
                <td class="wide-col">
                    <div class="representative-info">
                        ${nameDisplay}
                        ${partyIconHtml}
                    </div>
                    <div class="representative-detail">
                        <a class="detail-link" href="${detailLink}" target="_blank">${detailLink}</a>
                    </div>
                </td>
                <td class="text-center ${highlightColumn('twitter')}">${getFollowersOrAbsent(entity.twitter_followers || entity.twt_followers, 'a Twitter', true)}</td>
                <td class="text-center ${highlightColumn('instagram')}">${getFollowersOrAbsent(entity.instagram_followers || entity.ig_followers, 'an Instagram', true)}</td>
                <td class="text-center ${highlightColumn('facebook')}">${getFollowersOrAbsent(entity.facebook_followers || entity.fb_followers, 'a Facebook', true)}</td>
                <td class="text-center ${highlightColumn('all')}">${getFollowersOrAbsent(entity.total_followers, 'a ', true)}</td>
            `;

            tableBody.appendChild(row);
        });
    } else {
        console.error(`No table body found for the service: ${service}`);
    }

    showTableBody(service);
}
