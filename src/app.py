import sys
import logging
import app_config
import json 
import os

from dotenv import load_dotenv
from datetime import datetime, timedelta

from flask import Flask, redirect, render_template, request, session, url_for, current_app, g, jsonify
from flask_caching import Cache
from flask_session import Session
from pathlib import Path
from werkzeug.middleware.proxy_fix import ProxyFix
from ms_identity_web import IdentityWebPython
from ms_identity_web.adapters import FlaskContextAdapter
from ms_identity_web.errors import NotAuthenticatedError
from ms_identity_custom.aad import AADConfig

from ms_identity_custom.aad_conf import gen_aad_conf

# Member Office + Admin Helpers
from dashboard import retrieve_user_dashboard_data, retrieve_committee_dashboard_data, get_cutoff_date, generate_timeframe_map, get_committee_cutoff_date, get_committee_profile_by_id

from helpersDB import lookup_from_groups, get_user_profile_by_member_id, get_top_entities, get_top_ranked

# Committee Helpers
from filters import format_number_with_commas, format_number_with_letter, format_with_tooltip, format_representing, convert_possessive, find_average, find_standing, readable_date, capitalize_word, handle_missing_data, strip_word, add_text_tooltip, handle_missing_rank, handle_engagement, round_2, format_cutoff_label, handle_capitalization, format_data_cutoff, format_cutoff_button

from maps import timeframe_map
import requests 

load_dotenv()

sys.path.append('/app/src')

cache = Cache(config={'CACHE_TYPE': 'simple'})

"""
>> Microsoft Identity Platform repo: https://github.com/Azure-Samples/ms-identity-python-flask-webapp-authentication
"""

app = Flask(__name__, root_path=Path(__file__).parent)
cache.init_app(app)

app.config['GA_TRACKING_ID'] = os.getenv('GA_TRACKING_ID')

#  jinja filters for text formatting
app.jinja_env.filters['format_number_with_commas'] = format_number_with_commas
app.jinja_env.filters['format_number_with_letter'] = format_number_with_letter
app.jinja_env.filters['tooltip'] = format_with_tooltip
app.jinja_env.filters['format_representing'] = format_representing
app.jinja_env.filters['convert_possessive'] = convert_possessive
app.jinja_env.filters['find_standing'] = find_standing
app.jinja_env.filters['find_average'] = find_average
app.jinja_env.filters['readable'] = readable_date
app.jinja_env.filters['capitalize'] = capitalize_word
app.jinja_env.filters['handle_missing'] = handle_missing_data
app.jinja_env.filters['strip'] = strip_word
app.jinja_env.filters['text_tooltip'] = add_text_tooltip
app.jinja_env.filters['handle_rank'] = handle_missing_rank
app.jinja_env.filters['handle_engagement'] = handle_engagement
app.jinja_env.filters['round_two'] = round_2
app.jinja_env.filters['format_cutoff_label'] = format_cutoff_label
app.jinja_env.filters['handle_capitalization'] = handle_capitalization
app.jinja_env.filters['format_data_cutoff'] = format_data_cutoff
app.jinja_env.filters['format_cutoff_button'] = format_cutoff_button

app.config.from_object(app_config)              # Load Flask config file
Session(app)                                    # init the serverside session for the app 

LANDING_TYPE = os.environ.get("LANDING_TYPE")

error_400_path = 'errors/400.html'
error_401_path = 'errors/401.html'
error_404_path = 'errors/404.html'
login_path = 'login.html'
coming_soon_path = 'coming-soon.html'
redirect_to_prod_path = 'production.html'
progress_page='progress.html'

# Render 401 template on any not-authenticated error
app.register_error_handler(NotAuthenticatedError, lambda err: (render_template(error_401_path), err.code))

aad_configuration = AADConfig.parse_dict(gen_aad_conf('dict'))
app.logger.level = logging.INFO                             # Can set to DEBUG for verbose logs

if app.config.get('ENV') == 'production':
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

AADConfig.sanity_check_configs(aad_configuration)           # Sanity check for authentication
adapter = FlaskContextAdapter(app)                          # Instantiate Flask adapter
ms_identity_web = IdentityWebPython(aad_configuration, adapter)


@app.context_processor
def inject_ga_tracking_id():
    return dict(ga_tracking_id=app.config['GA_TRACKING_ID'])


def fetch_groups_from_graph_api(access_token):
    """
    Fetch user groups from Azure AD using the Graph API.
    """
    groups_url = "https://graph.microsoft.com/v1.0/me/memberOf"
    headers = {"Authorization": f"Bearer {access_token}"}
    all_groups = []

    try:
        while groups_url:
            response = requests.get(groups_url, headers=headers)
            response.raise_for_status()
            data = response.json()
            all_groups.extend(data.get('value', []))
            groups_url = data.get('@odata.nextLink')
    except requests.exceptions.RequestException as e:
        print(f"Error fetching groups from Graph API: {e}")
    
    return all_groups


"""
Landing page for auth
    Handles user authorization process following user authentication with MS Identity Platform. Checks all groups in token and compares to user groups in DimUserGroups then assigns app permissions according to the number of matching results found.
"""
@app.route('/')
@app.route('/sign_in_status')
def index():
    if g.identity_context_data.authenticated:
        current_app.logger.info("Current user successfully authenticated")
        
        try: 
            access_token = g.identity_context_data._access_token
        except Exception as e:
            print("Access token missing.")
        
        groups = fetch_groups_from_graph_api(access_token)
        
        current_app.logger.info(f"User [{g.identity_context_data._id_token_claims.get('preferred_username', 'UnknownUser')}] has {len(groups)} groups.")
        
        try:
            view_groups, session['group_type'], session['access_type'] = lookup_from_groups(groups)
        except Exception as e:
            print(f"Error processing groups: {e}")
            view_groups = []
            session['view_groups'] = []
            session['group_type'] = None

        if session.get('access_type') == 'ADMIN':                              # Check if user is admin
            session['member_id'] = 'ADMIN01'
            session['committee_id'] = 'ADMIN01'
            session['access_type'] = 'admin'
            session['view_groups'] = ['admin']
            current_app.logger.info('User status set to Administrator. Granting access to Leadership View.')

            return redirect(url_for('profile_page'))            # Handles office route and admin routes
        
        elif len(view_groups) == 1:                             # Else check for access to 1 dashboard
            if session['group_type'] == 'office':
                session['access_type'] = 'office'
                session['member_id'] = view_groups[0][0]
                session['member_name'] = view_groups[0][2]
                session['view_groups'] = view_groups[0]
                return redirect(url_for('profile_page'))
            else:
                session['access_type'] = 'committee'
                session['committee_id'] = view_groups[0][0]
                session['view_groups'] = view_groups[0]
                type_committee = view_groups[0][4]
                session['group_type'] = type_committee.lower()
                session['committee_name'] = f"{view_groups[0][2]} ({type_committee})"
                committee_id = session.get('committee_id')
                committee_type = session.get('group_type')
                if session['access_type'] != 'admin':
                    return render_committee_template(committee_id, committee_type)
        elif len(view_groups) == 0:                             # Else check for no access
            current_app.logger.info("No view groups found. None assigned.")
            session['view_groups'] = []
            session['access_type'] = 'null'
            return render_template(login_path, members=0)
        else:                                                   # Else user has access to multiple dash
            current_app.logger.info(f"User has access to {len(view_groups)} dashboards.")
            if session['group_type'] == 'office':
                session['view_groups'] = view_groups
                session['access_type'] = 'multiple'
                return render_template(login_path, members=view_groups)
            elif session.get('access_type') == 'committee': 
                session['committee_id'] = view_groups[0][0]
                session['view_groups'] = view_groups
                committee_id = session.get('committee_id')
                committee_type = session.get('group_type')
                session['access_type'] = 'committee'
                return render_template(login_path, members=view_groups)
            else:
                # both office and committee
                session['view_groups'] = view_groups
                committee_type = session.get('group_type')
                if session['access_type'] != 'admin':
                    # return render_committee_template(committee_id, committee_type)
                    return render_template(login_path, members=view_groups)
    else:
        current_app.logger.info("Unauthenticated user or Uptime ping.")
        if LANDING_TYPE == 'DEFAULT':
            return render_template(login_path)
        elif LANDING_TYPE == 'SOON':
            return render_template(coming_soon_path)
        elif LANDING_TYPE == 'PROD':
            return render_template(redirect_to_prod_path)
        else: 
            return render_template(error_401_path, message="Invalid landing type.")


@app.route('/set-default-landing', methods=['POST'])
def set_default_landing():
    global LANDING_TYPE
    LANDING_TYPE = 'DEFAULT'
    return jsonify(success=True)

@app.route('/secret-login')
def secret_login():
    return render_template('login.html')

"""
Office selection for access_type = multiple
    Handles profile selection for users who have access to more than one dashboard. Called in login.html when user selects an office from the dropdown.
"""
@app.route('/set_member_id', methods=['GET', 'POST'])
@ms_identity_web.login_required
def set_member_id():
    form_value_id = request.form.get('member_id', None)
    start_date, end_date = calc_and_set_dates(30)

    session['data_cutoff'] = '1 Month'

    if not form_value_id or len(form_value_id) > 8:
        committee_id = request.form.get('committee_id')

        session['committee_id'] = committee_id
        type_label, name = retrieve_type(committee_id)
        session['committee_name'] = name
        session['group_type'] = type_label
        return redirect(url_for('profile_page'))
    else:
        session['member_id'] = form_value_id
        return redirect(url_for('profile_page'))


def retrieve_type(committee_id):
    for item in session['view_groups']:
        if item[0] == committee_id:
            type_label= item[4].lower()
            name = f"{item[3]} ({type_label.capitalize()})"
            return type_label, name


def set_session_dates(start, end):
    """
    Set the provided dates in the Flask app session.
    """
    if session['access_type'] == 'admin' or session['access_type'] == 'multiple':
        session['profile_for_dates'] = session.get('profile_id', None)
    session['start_date'] = start.strftime('%Y-%m-%d')
    session['end_date'] = end.strftime('%Y-%m-%d')


def calc_and_set_dates(cutoff):
    """
    Calculate the start and end dates from the date cutoff and then set them in the Flask app session.
    """
    end_date = datetime.now()
    start_date = end_date - timedelta(days=cutoff)
 
    start_date = start_date.date()
    end_date = end_date.date()
    
    set_session_dates(start_date, end_date)

    return start_date, end_date


@app.route('/update_timeframe', methods=['GET', 'POST'])
@ms_identity_web.login_required
def update_timeframe():
    data = json.loads(request.data)

    selected_timeframe = data.get('timeframe', '1 Month')

    if selected_timeframe == 'Custom':
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        if start_date and end_date:
            session['start_date'] = start_date
            session['end_date'] = end_date
            session['data_cutoff'] = f"{start_date}-{end_date}"
            return jsonify({'status': 'success'}), 200
    else:
        data_cutoff = timeframe_map.get(selected_timeframe, 30)
        start_date, end_date = calc_and_set_dates(data_cutoff)
        session['start_date'] = start_date.strftime("%m/%d/%Y")
        session['end_date'] = end_date.strftime("%m/%d/%Y")
        session['data_cutoff'] = selected_timeframe

    return jsonify({'status': 'success'}), 200

def set_profile_access(profile_id=None, type=None):
    if profile_id is not None:
        session['profile_id'] = profile_id
        session['render_type'] = type

def render_user_profile(member_id):
    user_data = get_user_profile_by_member_id(member_id)
    if not user_data:
        return render_template(error_401_path, message="User data not found for the provided member ID.")
    
    session['member_name'] = user_data['last_name']
    set_profile_access(profile_id=member_id, type='user')


    cutoff_label = session.get('data_cutoff')
    if not cutoff_label or cutoff_label not in timeframe_map:
        calc_and_set_dates(30)
        session['data_cutoff'] = "1 Month"

    if 'start_date' not in session:
        calc_and_set_dates(30)


    data = retrieve_user_dashboard_data(member_id=member_id, user_data=user_data, start_date=session['start_date'], end_date=session['end_date'])

    current_app.logger.info(f"\n\n\nDays until complete data: {user_data.get('days_until_complete_data')}\n\n\n")
    if user_data.get('days_until_complete_data') > 0:
        return render_template(progress_page, 
                                user=user_data, 
                                collecting_data=user_data.get('days_until_complete_data'),
                                states=data.get('state_data', None), 
                                counts=data.get('counts', None), 
                                engagement_rate=data.get('engagement_rate', None),
                                party_data=data.get('party_data', None),
                                medians=data.get('medians', None),
                                post_count=data.get('post_count', None)
                                )
    
    date_limit = get_cutoff_date(member_id)
    custom_timeframe_map = generate_timeframe_map(date_limit)

    return render_template('profile.html', 
                            user=user_data, 
                            collecting_data=False,
                            twitter=data.get('twitter_daily', None), 
                            instagram=data.get('instagram_daily', None), 
                            facebook=data.get('facebook_daily', None), 
                            data_cutoff=data.get('data_cutoff', None), 
                            party_data=data.get('party_data', None), 
                            states=data.get('state_data', None), 
                            counts=data.get('counts', None), 
                            engagement_rate=data.get('engagement_rate', None),
                            changes=data.get('changes', None),
                            post_count=data.get('post_count', None),
                            daily_posts=data.get('daily_posts', None),
                            post_growth=data.get('post_growth', None),
                            medians=data.get('medians', None),
                            today=datetime.now().strftime("%B %d, %Y"),
                            timeframe_map=custom_timeframe_map,
                            cutoff_label=cutoff_label,
                            date_limit=date_limit
    )


def render_committee_template(committee_id, committee_type=None, timeframe_profile_id=None):
    if committee_id is None: 
        committee_id = timeframe_profile_id

    set_profile_access(profile_id=committee_id, type="committee")
    
    committee_profile = get_committee_profile_by_id(committee_id)
    profile_type = committee_profile.get("committee_lead", session.get("group_type", None))

    if 'start_date' not in session:
        calc_and_set_dates(30)

    cutoff_label = session.get('data_cutoff', '1 Month')
    if cutoff_label not in timeframe_map:
        start_date = session['start_date']
        end_date = session['end_date']
        cutoff_label = f"{start_date} - {end_date}"

    committee_data = retrieve_committee_dashboard_data(committee_id=committee_id, committee_data=committee_profile, start_date=session['start_date'], end_date=session['end_date'], profile_type=profile_type)

    date_limit = get_committee_cutoff_date(committee_id, profile_type)
    custom_timeframe_map = generate_timeframe_map(date_limit)

    return render_template('committee.html',
                            committee=committee_profile,
                            lead=profile_type,
                            twitter=committee_data.get('twitter_daily', None),
                            instagram=committee_data.get('instagram_daily', None),
                            facebook=committee_data.get('facebook_daily', None),
                            data_cutoff=committee_data.get('data_cutoff', None),
                            counts=committee_data.get('counts', None),
                            engagement_rate=committee_data.get('engagement_rate', None),
                            changes=committee_data.get('changes', None),
                            post_count=committee_data.get('post_count', None),
                            daily_posts=committee_data.get('daily_posts', None),
                            medians=committee_data.get('medians', None),
                            post_growth=committee_data.get('post_growth', None),
                            today=committee_data.get('today', datetime.now().strftime("%B %d, %Y")),
                            timeframe_map=custom_timeframe_map,
                            cutoff_label=cutoff_label,
                            date_limit=date_limit
                        )
"""
Handles routing to dashboard OR leadership view page. Retrieves the profile ID and access type from the current flask session, then checks whether the user has admin access. If admin, render leadership view. Else, load profile as user. 
"""
@app.route('/view', methods=['GET'])
@ms_identity_web.login_required
def profile_page():
    if 'start_date' not in session:
        calc_and_set_dates(30)
        session['data_cutoff'] = '1 Month'

    if session['access_type'] == 'admin':
        return render_template('admin.html', top=get_top_entities())

    if session['group_type'] == 'majority' or session['group_type'] == 'minority':
        committee_id = session.get('committee_id', None)
        committee_type = session.get('group_type', None)

        return render_committee_template(committee_id, committee_type)

    member_id = session.get('member_id', None)
    if not member_id:
        return render_template(error_401_path, message="Error loading page.")

    return render_user_profile(member_id)


def committee_page(committee_id, type_label):
    committee_id = request.form.get('committee_id')
    type_label, name = retrieve_type(committee_id)
    session['committee_name'] = name

    return render_committee_template(committee_id, type_label)


def get_profile_data(request_form=None):
    """
    Checks request.form data (passed as parameter) for `profile_type` and `profile_id`. If the request_form does not contain profile type or id, pulls these values from the session.

    Reason: Safari does not maintain form data through process of updating the timeframe, but the profile ID and type is used to determine which kind of profile the admin is viewing in leadership view. Adds to session for admin/leadership view in Safari. 

    Returns:
        - (str) profile ID for the profile being loaded
        - (str) profile type for the profile being loaded (expected to be either 'user' or 'committee')
    """
    profile_type = request_form.get("profile_type", None)
    if request_form is None or profile_type is None:       # If none, form emtpy & pull from session (Safari patch)
        profile_type = session['render_type']
        profile_id = session['profile_id']
    else: 
        session['render_type'] = profile_type 
        profile_id = request_form.get("profile_id", None)
        session['profile_id'] = profile_id

    return profile_id, profile_type


@app.route('/adminview', methods=['GET', 'POST'])
@ms_identity_web.login_required
def admin_profile_page():
    if session['access_type'] != 'admin':
        return render_template(error_401_path, message="Unauthorized access."), 401

    profile_id, profile_type = get_profile_data(request.form)

    profile_for_dates = session.get('profile_for_dates', None)
    session['profile_id'] = profile_id

    if not profile_id or not profile_type:
        return render_template(error_400_path, message="Error loading page."), 400

    if profile_type == 'user':
        if profile_for_dates != profile_id:
            if 'data_cutoff' not in session or session['data_cutoff'] == "1 Month":
                start_date, end_date = calc_and_set_dates(30)
                session['data_cutoff'] = "1 Month"
        
        return render_user_profile(profile_id)
    elif profile_type == 'committee':
        committee_lead = request.form.get('committee_lead')
        committee_id = request.form.get('committee_id')


        if profile_for_dates != committee_id:
            if 'data_cutoff' not in session or session['data_cutoff'] == "1 Month":
                start_date, end_date = calc_and_set_dates(30)
                session['data_cutoff'] = "1 Month"

        return render_committee_template(committee_id, committee_lead, profile_id)
    else:
        return render_template(error_404_path, message="Invalid profile type."), 404

@app.route('/get_top_users_by_service', methods=['GET'])
@ms_identity_web.login_required
@cache.cached(timeout=60*45, query_string=True)
def get_top_users_by_service(): 
    try:
        service = request.args.get('service')
        top_users = get_top_ranked(100, service)

        return jsonify(top_users)
    except Exception as e:
        current_app.logger.error(f'Error fetching top users: {e}')
        return index()
    

# Rankings page visible to all authenticated users
@app.route('/rankings')
@ms_identity_web.login_required
def rankings():
    top_users = get_top_ranked(100)

    return render_template('rankings.html', 
                           top=top_users)


if __name__ == '__main__':
    app.run(debug=False)
