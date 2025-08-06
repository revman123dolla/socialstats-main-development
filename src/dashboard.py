from connections.database import connect_sql, close_sql

from maps import abbreviations_map, timeframe_map

from datetime import timedelta, datetime, date
import datetime as dt

conn = None 
cursor = None

"""
START get_user_profile_by_member_id 
"""
def get_committee_by_id(committee_id):
    global conn, cursor

    query = """
        SELECT * FROM Committees
        WHERE committee_id = ?;
    """

    try:
        cursor.execute(query, (committee_id,))
        committee_data = cursor.fetchone()
        if committee_data:
            columns = [column[0] for column in cursor.description]
            return dict(zip(columns, committee_data))
        else:
            print(f"No profile found for committee ID: {committee_id}")
            return None
    except Exception as e:
        print(f"Error getting committee by ID: {e}")
        return None


def get_user_profile_by_member_id(query_id):
    """
    Retrieves a user's profile by their member ID from the DimMember table.

    Parameters:
    - member_id (int): The member ID of the user whose profile is being requested.

    Returns:
    - (dict): User profile data or None if not found.
    """
    global conn, cursor
    cursor, conn = connect_sql()
    
    query = """
        SELECT * FROM DimMember 
        WHERE member_id = ?;
        """
    
    try:
        cursor.execute(query, (query_id,))
        user_data = cursor.fetchone()
        if user_data:
            columns = [column[0] for column in cursor.description]
            return dict(zip(columns, user_data))
        else:
            # Try to lookup committee
            print(f"No profile found for member ID: {query_id} // checking for committees")
            committee_data = get_committee_by_id(query_id)
            conn.close()
            if committee_data:
                return committee_data
            return None
    except Exception as e:
        print(f"Error retrieving user profile by member ID: {e}")
        return None

"""
END get_user_profile_by_member_id
"""

"""
START get_user_daily_by_member_id
"""
def split_daily_data(daily_data):
    """
    Splits daily data into 3 separate objects according to service platform.
    """
    twitter_data = []
    instagram_data = []
    facebook_data = []
    
    for item in daily_data:
        if item['service_name'].lower() == 'twitter':
            twitter_data.append(item)
        elif item['service_name'].lower() == 'instagram':
            instagram_data.append(item)
        elif item['service_name'].lower() == 'facebook':
            facebook_data.append(item)
    
    return twitter_data, instagram_data, facebook_data


def sort_daily_data(twitter_data, instagram_data, facebook_data):
    twitter_data = sorted(twitter_data, key=lambda x: x['data_date'])
    instagram_data = sorted(instagram_data, key=lambda x: x['data_date'])
    facebook_data = sorted(facebook_data, key=lambda x: x['data_date'])
    
    return twitter_data, instagram_data, facebook_data


def manage_daily_data(daily_data):
    twitter_data, instagram_data, facebook_data = split_daily_data(daily_data)
    sorted_data = sort_daily_data(twitter_data, instagram_data, facebook_data)

    return sorted_data


def execute_sql_query(cursor, query, parameters=None):
    cursor.execute(query, parameters if parameters else ())
    return cursor.fetchall()


def get_most_recent_date(cursor, member_id, cutoff_date):
    recent_date_query = "SELECT MAX(data_date) FROM FactDailyData WHERE member_id = ?"
    if cutoff_date:
        recent_date_query += " AND data_date <= ?"
        cursor.execute(recent_date_query, (member_id, cutoff_date))
    else:
        cursor.execute(recent_date_query, (member_id,))
    return cursor.fetchone()[0]

def fetch_member_data(cursor, member_id, oldest_date, most_recent_date):
    data_query = """
        SELECT * FROM FactDailyData
        WHERE member_id = ? 
        AND data_date BETWEEN ? AND ?
    """
    return execute_sql_query(cursor, data_query, (member_id, oldest_date, most_recent_date))


def process_member_data(rows):
    if not rows:
        return None, None, None

    columns = [column[0] for column in cursor.description]
    daily_data = [dict(zip(columns, row)) for row in rows]

    twt_data, ig_data, fb_data = manage_daily_data(daily_data)
    return twt_data, ig_data, fb_data


def get_user_daily_by_member_id(member_id, start_date=None, end_date=None):
    global conn, cursor
    cursor, conn = connect_sql()

    try:
        most_recent_date = get_most_recent_date(cursor, member_id, end_date)

        if most_recent_date:
            rows = fetch_member_data(cursor, member_id, start_date, most_recent_date)
            twt_data, ig_data, fb_data = process_member_data(rows)

            most_recent_engagement_rate = ig_data[-1]['engagement_rate'] if ig_data else None
            date_engagement_rate = ig_data[-1]['data_date'] if ig_data else None
            engagement_rate = {"er_rate": most_recent_engagement_rate, "er_date": date_engagement_rate}

            return twt_data, ig_data, fb_data, start_date, engagement_rate
        
        else:
            print(f"No data available for member ID: {member_id}")
            return None, None, None, None, None
    except Exception as e:
        print(f"Error retrieving daily data by member ID: {e}")
        return None, None, None, None, None
    finally:
        conn.close()
"""
END get_user_daily_by_member_id
"""

"""
START extend_missing_dates
"""
def extend_missing_dates(data, start_date=None, end_date=None):
    if not data or start_date is None or end_date is None:
        return data
    
    data.sort(key=lambda x: x['data_date'])
    
    start_date = datetime.strptime(start_date, '%Y-%m-%d')
    end_date = datetime.strptime(end_date, '%Y-%m-%d')

    filled_data = []
    current_date = start_date
    
    index = 0
    
    while index < len(data) and current_date < data[0]['data_date']:
        new_entry = data[0].copy()
        new_entry['data_date'] = current_date
        filled_data.append(new_entry)
        current_date += timedelta(days=1)
    
    while index < len(data):
        filled_data.append(data[index])
        next_date = current_date + timedelta(days=1)
        
        while index < len(data) - 1 and next_date < data[index + 1]['data_date']:
            new_entry = data[index].copy()
            new_entry['data_date'] = next_date
            filled_data.append(new_entry)
            next_date += timedelta(days=1)
        
        current_date = next_date
        index += 1

    last_data = data[-1]
    while current_date <= end_date:
        new_entry = last_data.copy()
        new_entry['data_date'] = current_date
        filled_data.append(new_entry)
        current_date += timedelta(days=1)
    
    return filled_data


"""
END extend_missing_dates
"""


"""
START get_30_day_percent_change
"""
def calculate_percent_change(old, new, decimals=2):
    """
    Calculate the percent change for the provided numbers.

    Returns:
        - (str): formatted string rounded to 2 decimals with a percent sign for display on the account dashboard 'percent change' metric
    """
    if old is None or new is None or old == 0:
        return None
    change = ((new - old) / old) * 100
    rounded_change = round(change, decimals)
    return f"+{rounded_change}%" if rounded_change > 0 else f"{rounded_change}%"


def sum_metrics(metrics_list):
        """
        Sums all numbers in the provided list and returns a dict of the sums.

        Returns:
            - sums (dict): dictionary with keys followers, following, posts and values == summed counts for each
        """
        sums = {}

        if len(metrics_list) == 0:
            return None
        for metric in ['followers', 'following', 'posts']:
            metric_sum = 0
            for item in metrics_list:
                if metric in item and item[metric] is not None:
                    metric_sum += item[metric]
            sums[metric] = metric_sum
        return sums


def calc_data_totals(data, condition_date, date_dict=None, testing_note=None):
    """
    Identifies the data date object to use in the percent change calculation. Sums the values for follower/following/post counts and returns the value. Adjusts the condition target date according to the dates provided in date_dict (this handles instances were a day prior to `today` was used in the case of missing data).

    Returns:
        - summed_data (dict): dictionary containing the summed values/integers for followers/following/posts 
    """
    data_totals = []
    for service in data:
        if service is None or len(service) < 1:
            continue
        extracted_data = None
        
        service_key = service[0]['service_name']

        """
        typeerror: string indices must be integers, not 'str'
        """
        if date_dict is not None: 
            condition_date = date_dict[service_key]

        """
        

        item['data_date'] = datetime.datetime(2024, 3, 31, 0, 0)
        item['data_date'].date() = datetime.date(2024, 3, 31)
        condition_date = '2024-03-31'
        """
        for item in service:
            if item['data_date'].strftime('%Y-%m-%d') == condition_date or item['data_date'].date() == condition_date:
                extracted_data = item 
                break

        if extracted_data is not None:
            data_totals.append(extracted_data)
        elif extracted_data is None:
            print(f"Error finding extracted data for {len(service)} days {service[0].get('service_name')} {testing_note}\n\n\n")
    summed_data = sum_metrics(data_totals)

    return summed_data


def grab_two_days_data(service_data, recent_target_date, cutoff_target_date):
    """
    Used to grab the data for the `recent` and `cutoff` days in the percent change calculations.
    
    returns:
        - recent_data: data for the most recent date in the range
        - cutoff_data: data for the cutoff date (oldest date in the range)
    """
    recent_data, cutoff_data = None, None

    recent_target_date = datetime.strptime(recent_target_date, "%Y-%m-%d").date()
    cutoff_target_date = datetime.strptime(cutoff_target_date, "%Y-%m-%d").date()

    for item in service_data:
        item_date = item['data_date'].date() if hasattr(item['data_date'], 'date') else item['data_date']

        if item_date == recent_target_date:
            recent_data = item
        elif item_date == cutoff_target_date:
            cutoff_data = item

        if recent_data is not None and cutoff_data is not None:
            break

    return recent_data, cutoff_data


def fill_recent_data(service_data, recent_data, recent_date):
    """
    Handles cases where data used for the `recent` day is missing. Moves backwards by one day until a day is found with data that can be used for the percent change calculation. If recent data already contains data, returns data as it was passed in.
    """
    jumpback = 0
    recent_results = []
    while not recent_data or recent_data is None:
        jumpback += 1
        recent_date = dt.date.today() - dt.timedelta(days=jumpback)
        for item in service_data:
            if item['data_date'].date() == recent_date:
                recent_data = item
                recent_results.append(recent_date)
    
    if len(recent_results) == 0:
        recent_results = [recent_date]

    return recent_data, recent_results


def manage_change_calculation_for_service(service_data, recent, cutoff):
        """
        Finds data for `recent` target date and `cutoff` target date.

        Returns:
            - (dict): percent change between recent and cutoff data for a platform/service's follower, following, and post counts 
        """
        if not service_data or len(service_data) < 1:
            return None

        recent_data, cutoff_data = grab_two_days_data(service_data, recent, cutoff)
        recent_data, recent_results = fill_recent_data(service_data, recent_data, recent)
        
        if not recent_data and not cutoff_data:
            return None

        return_results = {
            'followers': calculate_percent_change(cutoff_data.get('followers', None), recent_data.get('followers', None)),
            'following': calculate_percent_change(cutoff_data.get('following', None), recent_data.get('following', None)),
            'posts': calculate_percent_change(cutoff_data.get('posts', None), recent_data.get('posts', None))
        }
        
        return return_results, recent_results

def calculate_platform_changes(services_data, recent, cutoff, percent_changes, queried_recent_dates):
    """
    Calculates the percent change for all platform data between `recent` and `cutoff` dates.

    Returns:
        - percent changes (dict): contains calculated percent change values
        - queried recent dates (dict): contains the date queried for each platform for use in total calculations
    """
    for service_name, service in zip(['twitter', 'instagram', 'facebook'], services_data):
        if service and len(service) != 0:
            changed_values, recent_results = manage_change_calculation_for_service(service, recent, cutoff)
            percent_changes[service_name] = changed_values

            if len(recent_results) > 0:                     # Log queried dates to be used in total calculations
                for date in recent_results:
                    queried_recent_dates[service_name] = date

    return percent_changes, queried_recent_dates


def fill_recent_totals_data(services_data, recent, queried_recent_dates):
    """
    Gets total values for the recent target date. Also handles instances where recent_totals is empty because data has not yet been called for today. To handle this case, calls in a loop that backtracks one day at a time until a day with data is found.

    Returns:
        - recent_totals: follower/following/post count totals for the recent target date
    """
    recent_totals = calc_data_totals(services_data, recent, queried_recent_dates, 'recent1')

    jumpback = 0
    while not recent_totals or recent_totals is None:
        jumpback += 1
        recent = dt.date.today() - dt.timedelta(days=jumpback)
        recent_totals = calc_data_totals(services_data, recent, 'recent')

    return recent_totals


def get_totals_values(services_data, recent, cutoff, queried_recent_dates):
    """
    Grab & calculate necessary values for the recent total values and cutoff total values used when calculating the total percent change.

    Returns:
        - recent_totals and cutoff_totals to be used when calculating the percent change for total follower/following/post counts
    """
    recent_totals = fill_recent_totals_data(services_data, recent, queried_recent_dates)
    cutoff_totals = calc_data_totals(services_data, cutoff, testing_note='cutoff')

    return recent_totals, cutoff_totals


def calculate_total_percent_change(services_data, recent, cutoff, queried_recent_dates):
    """
    Get values for total followers/following/posts for recent date and cutoff date, then calculate percent change.

    Returns:
        - total_counts (dict): value to be written to percent_changes where key = 'total'
    """
    recent_totals, cutoff_totals = get_totals_values(services_data, recent, cutoff, queried_recent_dates)

    total_counts = {}
    for metric in ['followers', 'following', 'posts']:
        total_counts[metric] = calculate_percent_change(cutoff_totals[metric], recent_totals[metric])

    return total_counts


def get_range_percent_change(twitter=None, instagram=None, facebook=None, start_date=None, end_date=None):
    """
    Used for both committee and member percent change. Calculates the percent change for the date range (date_start-date_cutoff_limit) for each platform that contains data. Also calculates the total percent change between the total follower/following/post count for the provided platforms.

    Returns:
        - percent_changes (dict): a dict where each key is a service_name or 'total' and the values are the followers, following, and post count percent change over time. Also includes a key 'total' where the value is the percent change for all platforms provided with non-null data values. Percent change values are formatted as strings, rounded to 2 decimals, and contain a percent sign for immediate use on the app dashboard (aka no add'l formatting required). 
    """
    if not twitter and not instagram and not facebook: 
        return None

    # Initialize used variables
    # recent, cutoff = initialize_dates_percent_change(start_date, end_date, date_cutoff_limit)
    queried_recent_dates, percent_changes = {}, {}
    services_data = [twitter, instagram, facebook]          # Actual data remains unchanged, but compiled into one list to easily pass to other functions

    percent_changes, queried_recent_dates = calculate_platform_changes(services_data, end_date, start_date, percent_changes, queried_recent_dates)
    percent_changes['total'] = calculate_total_percent_change(services_data, end_date, start_date, queried_recent_dates)

    return percent_changes

"""
END get_30_day_percent_change
"""


"""
START get_user_counts
"""
def execute_count_query(cursor, extra_conditions):
    base_query = """
        SELECT COUNT(*) FROM DimMember 
        WHERE active = 1
        AND NOT (member_id LIKE 'ADMIN%' OR member_id LIKE 'TEST%')
    """
    query = base_query + extra_conditions
    try:
        cursor.execute(query)
        return cursor.fetchone()[0]
    except Exception as e:
        print(f"Error executing count query: {e}")
        return 0


def get_state_counts(cursor):
    state_counts = {}
    state_query = """
        SELECT state_name, 
               COUNT(*) as total_users,
               SUM(CASE WHEN current_twt != 0 THEN 1 ELSE 0 END) as twt_users,
               SUM(CASE WHEN current_ig != 0 THEN 1 ELSE 0 END) as ig_users,
               SUM(CASE WHEN current_fb != 0 THEN 1 ELSE 0 END) as fb_users
        FROM DimMember 
        WHERE active = 1
        AND NOT (member_id LIKE 'ADMIN%' OR member_id LIKE 'TEST%')
        GROUP BY state_name;
    """
    try:
        cursor.execute(state_query)
        for state, total, twt, ig, fb in cursor.fetchall():
            state_key = f'{state.strip()}_users'
            state_counts[state_key] = {'total_users': total, 'twt_users': twt, 'ig_users': ig, 'fb_users': fb}
    except Exception as e:
        print(f"Error getting state counts: {e}")
    return state_counts


def get_user_counts():
    global conn, cursor
    cursor, conn = connect_sql()

    counts = {key: execute_count_query(cursor, condition) for key, condition in {
        'total_users': "",
        'twt_users': "AND current_twt != 0",
        'ig_users': "AND current_ig != 0",
        'fb_users': "AND current_fb != 0",
        'rep_users': "AND party_affiliation = 'Republican'",
        'dem_users': "AND party_affiliation = 'Democrat'",
        'rep_twt_users': "AND current_twt != 0 AND party_affiliation = 'Republican'",
        'dem_twt_users': "AND current_twt != 0 AND party_affiliation = 'Democrat'",
        'rep_ig_users': "AND current_ig != 0 AND party_affiliation = 'Republican'",
        'dem_ig_users': "AND current_ig != 0 AND party_affiliation = 'Democrat'",
        'rep_fb_users': "AND current_fb != 0 AND party_affiliation = 'Republican'",
        'dem_fb_users': "AND current_fb != 0 AND party_affiliation = 'Democrat'"
    }.items()}

    state_counts = get_state_counts(cursor)
    counts.update(state_counts)

    try:
        return counts
    finally:
        conn.close()

"""
END get_user_counts
"""

"""
START compile_profile_medians
"""


def calculate_median(data, type=None):
    non_zero_floats = [float(item[0]) for item in data if item[0] is not None and float(item[0]) != 0]
    # print(f'non_zero_floats:\n {non_zero_floats}')
    excluded_zeros_count = len(data) - len(non_zero_floats)
    # print(f'excluded_zeros_count:\n {non_zero_floats}')

    non_zero_floats.sort()
    n = len(non_zero_floats)
    # print(f'non_zero_floats_sorted:\n {non_zero_floats}')
    # print(f'n:\n {n}')

    if n == 0:
        median = 0
    elif n % 2 == 0:
        median = (non_zero_floats[n//2 - 1] + non_zero_floats[n//2]) / 2
    else:
        median = non_zero_floats[n//2]

    if type == 'engagement':
        rounded_median = round(median, 2)
    else:
        rounded_median = round(median)

    return rounded_median, excluded_zeros_count


def create_median_query(type='total', party=None, state=None, member=None, social=None):

    party_query = f"AND DimMember.party_affiliation = '{party}'" if party else ''
    state_query = f"AND DimMember.state_name = '{state.capitalize()}'" if state else ''
    member_query = f"AND FactDailyData.member_id = '{member}'" if member else ''

    social_query = f"AND FactDailyData.service_name = '{social}'" if social else ''

    if type == 'engagement':
        type_query = 'FactDailyData.engagement_rate'
    elif type == 'talking':
        type_query = 'DimMember.talking_about'
    else: 
        type_query = 'FactDailyData.followers'

    if len(party_query) > 0 or len(state_query) > 0 or len(member_query) > 0 or len(social_query):
        query = f"""
            SELECT {type_query}
            FROM FactDailyData
            JOIN DimMember ON FactDailyData.member_id = DimMember.member_id
            WHERE FactDailyData.data_date = (SELECT MAX(data_date) FROM FactDailyData WHERE {type_query} IS NOT NULL {social_query})
            AND {type_query} IS NOT NULL
            AND DimMember.active = 1
            {member_query}
            {party_query}
            {state_query}
            {social_query}
        """
    else:
        query = f"""
            SELECT {type_query} FROM FactDailyData
            WHERE data_date = (SELECT MAX(data_date) FROM FactDailyData WHERE {type_query} IS NOT NULL {social_query})
            AND {type_query} IS NOT Null
        """

    return query


def find_median(type='total', party=None, state=None, member=None, social=None):
    """
    type = total, engagement, talking
    party = all, rep, dem
    state = all, {state_name}
    """
    query = create_median_query(type, party, state, member, social)

    # print(query)

    global cursor, conn 
    cursor, conn = connect_sql()
    
    cursor.execute(query)
    data = cursor.fetchall()
    # print(f"DATA:\n{data}")
    close_sql(cursor, conn)

    if not data:
        # print('[NO DATA] Median query resulted in empty response. Returning None.')
        return None, None
    
    median, excluded = calculate_median(data, type)

    return median, excluded


def get_member_id_info(member_id) -> dict:
    global cursor, conn 
    cursor, conn = connect_sql()

    query = """
        SELECT  party_affiliation, 
                state_name
        FROM DimMember
        WHERE member_id = ?
        AND active = 1;            
    """

    cursor.execute(query, member_id)
    result = cursor.fetchone()
    close_sql(cursor, conn)
    
    opp_party = 'Democrat' if result[0] == 'Republican' else 'Republican'
    member_data = {
        'own_party': result[0],
        'opp_party': opp_party,
        'state': result[1]
    }

    return member_data


def compile_profile_medians(member=None):
    member_data_map = get_member_id_info(member)
    medians = {}

    types = {'engagement': 'engagement', 'talking': 'talking_about'}

    for type_item, key_name in types.items():
        own_party_val, own_excluded = find_median(type=type_item, party=member_data_map['own_party'])
        opp_party_val, opp_excluded = find_median(type=type_item, party=member_data_map['opp_party'])
        state_val, state_excluded = find_median(type=type_item, state=member_data_map['state'])
        
        medians[key_name] = {
            'own_party': own_party_val, 
            'own_party_excluded': own_excluded,
            'opp_party': opp_party_val,
            'opp_party_excluded': opp_excluded,
            'state': state_val, 
            'state_excluded': state_excluded
        }
    
    # calc total followers per party/state and break into 3 platforms
    totals= {}
    for service in abbreviations_map:
        own_party_val, own_excluded = find_median(type='total', party=member_data_map['own_party'], social=service)
        opp_party_val, opp_excluded = find_median(type='total', party=member_data_map['opp_party'], social=service)
        state_val, state_excluded = find_median(type='total', state=member_data_map['state'], social=service)
        
        totals[service] = {
            'own_party': own_party_val, 
            'own_party_excluded': own_excluded,
            'opp_party': opp_party_val,
            'opp_party_excluded': opp_excluded,
            'state': state_val, 
            'state_excluded': state_excluded
        }

    medians['followers'] = totals
    return medians

"""
END compile_profile_medians
"""

"""
START get_post_count
"""

def build_post_count_query(data_date=None):
    query = """
        SELECT  service_name,
                posts
        FROM FactDailyData
        WHERE member_id = ?
        AND posts IS NOT Null
    """
    if not data_date:
        query += 'AND data_date = (SELECT MAX(data_date) FROM FactDailyData)'
    else:
        query += f"AND data_date = '{data_date}'"

    return query 

global jumpback_days
jumpback_days = 0

def query_post_count(member_id=None, date_cutoff=None):
    query = build_post_count_query(date_cutoff)
    global cursor, conn 
    cursor, conn = connect_sql()
    cursor.execute(query, member_id)
    results = cursor.fetchall()
    close_sql(cursor, conn)
    return results 

def get_post_count(member_id, date_cutoff=None):
    global jumpback_days
    jumpback_days += 1

    results = query_post_count(member_id=member_id, date_cutoff=date_cutoff)

    max_retries = 5
    retry_count = 0

    while not results:
        retry_count += 1
        if retry_count > max_retries:
            break
        print("No results.")
        date_cutoff = dt.date.today() - dt.timedelta(days=jumpback_days)
        formatted_date_cutoff = date_cutoff.strftime('%Y-%m-%d')
        results = query_post_count(member_id=member_id, date_cutoff=formatted_date_cutoff)
    
    count = {'twitter': None, 'instagram': None}
    for service_name, posts in results:
        if service_name == 'twitter':
            count['twitter'] = posts
        elif service_name == 'instagram':
            count['instagram'] = posts

    return count

"""
END get_post_count 
"""

"""
START get_post_growth
"""
def process_post_results(results, input_start_date, input_end_date):
    """
    Processes social media post results between given start and end dates.
    Ensures every date within the specified window is filled, either with actual data or by propagating counts from the nearest date.
    """
    processed_results = {}
    previous_counts = {}
    reset = {}

    start_date = datetime.strptime(input_start_date, '%Y-%m-%d')
    end_date = datetime.strptime(input_end_date, '%Y-%m-%d') - timedelta(days=1)

    for platform, data in results.items():
        if platform not in processed_results:
            processed_results[platform] = {}
            previous_counts[platform] = {}

        sorted_data = sorted(data, key=lambda x: x[0])
        data_dict = {date.strftime('%m-%d-%Y'): posts for date, posts in sorted_data}
        reset[platform] = next(iter(data_dict), None)

        current_date = start_date
        while current_date <= end_date:
            date_str = current_date.strftime('%m-%d-%Y')
            posts = data_dict.get(date_str)

            if posts is None:
                last_date_str = (current_date - timedelta(days=1)).strftime('%m-%d-%Y')
                posts = previous_counts[platform].get(last_date_str, 0)

            previous_post_count = previous_counts[platform].get((current_date - timedelta(days=1)).strftime('%m-%d-%Y'), 0)
            post_change = max(posts - previous_post_count, 0)
            processed_results[platform][date_str] = post_change
            previous_counts[platform][date_str] = posts

            current_date += timedelta(days=1)

    old_dates = {}
    for platform in processed_results:
        oldest_date = min(processed_results[platform], key=lambda d: datetime.strptime(d, '%m-%d-%Y'))
        old_dates[platform] = processed_results[platform][oldest_date]
        processed_results[platform][oldest_date] = 0
    
    for platform, data_date in reset.items():
        if date:
            processed_results[platform][data_date] = 0

    return processed_results, old_dates


def find_post_change(old_dates, new_dates):
    """
    Takes the old and new dates data and calculates the percent change for any platforms present in both.
    """
    result = {}

    def percent_change(old, new):
        if old == 0:
            return "0.00%"
        change = ((new - old) / old) * 100
        formatted_change = "{:.2f}%".format(change)
        return formatted_change

    for platform in old_dates.keys():
        if platform in new_dates:
            change = percent_change(old_dates[platform], new_dates[platform])
            result[platform] = change

    return result


def get_post_growth(member, today_count, start_date=None, end_date=None):
    """
    Return a dict of (num_days - 1) post counts for a user for twitter and instagram, when data is available.
    """
    try:
        social_queries = {}
        twitter, instagram = False, False
        if today_count.get('twitter'):
            twitter = True
            social_queries['twitter'] = "AND service_name = 'twitter'"
        if today_count.get('instagram'):
            instagram = True
            social_queries['instagram'] = "AND service_name = 'instagram'"

        unfiltered_results = {}

        if twitter is False and instagram is False:
            return None
        
        global cursor, conn 
        cursor, conn = connect_sql()
        for platform_name, platform_query in social_queries.items():
            query = f"""
                SELECT  data_date,
                        posts 
                FROM FactDailyData
                WHERE member_id = ?
                AND data_date >= ?
                AND data_date <= ?
                {platform_query}
            """

            cursor.execute(query, member, start_date, end_date)
            results = cursor.fetchall()

            sorted_results = sorted(results, key=lambda x: x[0])
            unfiltered_results[platform_name] = sorted_results

        close_sql(cursor, conn)

        daily_post_counts, old_dates = process_post_results(unfiltered_results, start_date, end_date)

        percent_change = find_post_change(old_dates, today_count)

        return daily_post_counts, percent_change
    except Exception as e:
        print(f"Error retrieving post growth: {e}")

"""
END get_post_growth 
"""

def get_recent_state_comparison():
    """
    Retrieves all rows with the most recent date for type 'state' from the DimComparison table.

    Returns:
    - (list of dicts): List of data for the most recent 'state' comparisons or an empty list if not found.
    """
    global cursor, conn 
    cursor, conn = connect_sql()

    query = """
        SELECT *
        FROM DimComparison
        WHERE type = 'state'
        AND date = (
            SELECT MAX(date)
            FROM DimComparison
            WHERE type = 'state'
        );
    """
    
    try:
        cursor.execute(query)
        state_data = cursor.fetchall()
        if state_data:
            columns = [column[0] for column in cursor.description]
            response = [dict(zip(columns, row)) for row in state_data]
            return response
        else:
            print("No state comparison found.")
            return []
    except Exception as e:
        print(f"Error getting recent state comparison: {e}")
        return []


def get_recent_party_comparison():
    """
    Retrieves the most recent rows with type 'party' from DimComparison for 'republican' and 'democrat'.

    Returns:
    - (dict): A dictionary containing data for both 'republican' and 'democrat', or None if not found.
    """
    global cursor, conn
    cursor, conn = connect_sql()

    try:
        query = """
            SELECT TOP 2 * FROM DimComparison
            WHERE type = 'party'
            ORDER BY date DESC;
        """
        cursor.execute(query)
        party_data = cursor.fetchall()

        if party_data:
            columns = [column[0] for column in cursor.description]
            republican_row = dict(zip(columns, party_data[0])) if len(party_data) > 0 else {}
            democrat_row = dict(zip(columns, party_data[1])) if len(party_data) > 1 else {}
            
            party_comparison_data = {
                'Republican': republican_row,
                'Democrat': democrat_row
            }

            return party_comparison_data
        else:
            print("No recent party comparison data found.")
            return {}

    except Exception as e:
        print(f"Error getting recent party comparison: {e}")
        return {}
    finally:
        conn.close()


def compile_office_dashboard_data(user_data, cutoff_date, user_counts, engagement_rate, percent_change, post_count, daily_posts, post_growth, medians, party_data, state_data, twitter_daily, instagram_daily, facebook_daily):
    return { 
        "user": user_data,
        "data_cutoff": cutoff_date,
        "counts": user_counts,
        "engagement_rate": engagement_rate,
        "changes": percent_change,
        "post_count": post_count,
        "daily_posts": daily_posts,
        "post_growth": post_growth,
        "medians": medians,
        "party_data": party_data,
        "state_data": state_data,
        "twitter_daily": twitter_daily,
        "instagram_daily": instagram_daily,
        "facebook_daily": facebook_daily,
        "today": datetime.now().strftime("%B %d, %Y")
    }


def convert_date_range(start_date, end_date):
    def try_parse_date(date_input, formats):
        if isinstance(date_input, datetime):
            return date_input
        elif isinstance(date_input, date):
            return datetime.combine(date_input, datetime.min.time())
        elif isinstance(date_input, str):
            for fmt in formats:
                try:
                    return datetime.strptime(date_input, fmt)
                except ValueError:
                    continue
        raise ValueError(f"Date format for '{date_input}' is not supported.")

    date_formats = ["%Y-%m-%d", "%Y-%m-%d %H:%M:%S.%f", "%m/%d/%Y"]

    start_date_dt = try_parse_date(start_date, date_formats)
    end_date_dt = try_parse_date(end_date, date_formats)

    start_date_simple = start_date_dt.strftime("%Y-%m-%d")
    end_date_simple = end_date_dt.strftime("%Y-%m-%d")

    return start_date_simple, end_date_simple



def retrieve_user_dashboard_data(member_id=None, user_data=None, start_date=None, end_date=None):
    if not member_id or not user_data:
        print('Error retrieving dashboard data - member_id not provided.')
        return None 
    start_date_simple, end_date_simple = convert_date_range(start_date, end_date)

    party_data = get_recent_party_comparison()
    state_data = get_recent_state_comparison()  

    twitter_daily, instagram_daily, facebook_daily, data_cutoff, engagement_rate = get_user_daily_by_member_id(member_id, start_date=start_date_simple, end_date=end_date_simple)
        
    twitter_daily = extend_missing_dates(twitter_daily, start_date=start_date_simple, end_date=end_date_simple)
    instagram_daily = extend_missing_dates(instagram_daily, start_date=start_date_simple, end_date=end_date_simple)
    facebook_daily = extend_missing_dates(facebook_daily, start_date=start_date_simple, end_date=end_date_simple)

    percent_change = get_range_percent_change(twitter_daily, instagram_daily, facebook_daily, start_date=start_date_simple, end_date=end_date_simple)

    if not isinstance(data_cutoff, str): 
        cutoff_date = data_cutoff.strftime("%B %d, %Y") if data_cutoff else "No Data"
    else:
        data_cutoff_dt = datetime.strptime(data_cutoff, "%Y-%m-%d")
        cutoff_date = data_cutoff_dt.strftime("%B %d, %Y")
    
    today = dt.date.today()

    user_counts = get_user_counts()
    medians = compile_profile_medians(member_id)
    post_count = get_post_count(member_id, today)
    
    result = get_post_growth(member_id, post_count, start_date=start_date_simple, end_date=end_date_simple)
    if result is None: 
        daily_posts, post_growth = None, None 
    else: 
        daily_posts, post_growth = result
    data = compile_office_dashboard_data(user_data, cutoff_date, user_counts, engagement_rate, percent_change, post_count, daily_posts, post_growth, medians, party_data, state_data, twitter_daily, instagram_daily, facebook_daily)
    # print(data)
    return data
    

def get_cutoff_date(member_id):
    cursor, conn = connect_sql()
    
    handle_query = """
        SELECT current_twt, current_ig, current_fb FROM DimMember WHERE member_id = ?
    """
    cursor.execute(handle_query, (member_id,))
    data = cursor.fetchone()
    # print(data)
    services = []
    if data[0] is not None:
        services.append("service_name = 'twitter'")
    if data[1] is not None:
        services.append("service_name = 'instagram'")
    if data[2] is not None:
        services.append("service_name = 'facebook'")
    
    if services:
        service_conditions = ' OR '.join(services)
        oldest_date_query = f"""
            SELECT TOP 1 data_date FROM FactDailyData
            WHERE member_id = ? AND ({service_conditions})
            GROUP BY data_date
            HAVING COUNT(DISTINCT service_name) = {len(services)}
            ORDER BY data_date ASC
        """
        # print('\n\n', oldest_date_query)
        cursor.execute(oldest_date_query, (member_id,))
        result = cursor.fetchone()
        data_date = result[0] if result else None
    else:
        data_date = None
    
    close_sql(cursor, conn)
    return data_date


def generate_timeframe_map(limit):
    """
    Generate a map of timeframes that are within the specified limit from today.
    
    Returns:
        dict: A dictionary of timeframes with dates that are within the limit.
    """
    today = dt.date.today()
    result = {}
    
    if limit is None:
        limit = today
    elif isinstance(limit, dt.datetime):
        limit = limit.date()
    
    for name, days in timeframe_map.items():
        past_date = today - dt.timedelta(days=days)
        # print(f"PAST DATE: {past_date}\nLIMIT: {limit}")
        if past_date >= limit:
            result[name] = past_date

    return result

"""
COMMITTEE DASHBOARD MASTER
"""

"""START get_committee_daily_by_id """

def get_most_recent_committee_date(cursor, committee_id, cutoff_date):
    recent_date_query = "SELECT MAX(data_date) FROM DailyDataCommittees WHERE committee_id = ?"
    if cutoff_date:
        recent_date_query += " AND data_date <= ?"
        cursor.execute(recent_date_query, (committee_id, cutoff_date))
    else:
        cursor.execute(recent_date_query, (committee_id,))
    return cursor.fetchone()[0]

def fetch_committee_data(cursor, committee_id, committee_type, oldest_date, most_recent_date):
    data_query = """
        SELECT * FROM DailyDataCommittees
        WHERE committee_id = ?
        AND data_date BETWEEN ? AND ?
    """
    cursor.execute(data_query, (committee_id, oldest_date, most_recent_date))
    return cursor.fetchall()

def process_committee_data(cursor, rows):
    if not rows:
        return None, None, None

    columns = [column[0] for column in cursor.description]
    daily_data = [dict(zip(columns, row)) for row in rows]

    twt_data, ig_data, fb_data = manage_daily_data(daily_data)
    return twt_data, ig_data, fb_data

def get_committee_daily_by_id(committee_id, committee_type, start_date=None, end_date=None, num_days=30):
    global conn, cursor
    cursor, conn = connect_sql()

    try:
        most_recent_date = get_most_recent_committee_date(cursor, committee_id, end_date)

        if most_recent_date:
            if start_date is None:
                oldest_date_in_range = most_recent_date - timedelta(days=num_days)
            else:
                oldest_date_in_range = start_date

            rows = fetch_committee_data(cursor, committee_id, committee_type, oldest_date_in_range, most_recent_date)
            twt_data, ig_data, fb_data = process_committee_data(cursor, rows)

            most_recent_engagement_rate = ig_data[-1]['engagement_rate'] if ig_data else None
            date_engagement_rate = ig_data[-1]['data_date'] if ig_data else None
            engagement_rate = {"er_rate": most_recent_engagement_rate, "er_date": date_engagement_rate}

            return twt_data, ig_data, fb_data, start_date, engagement_rate
        
        else:
            print(f"No data available for Committee ID: {id}")
            return None, None, None, None, None
    except Exception as e:
        print(f"Error: {e}")
        return None, None, None, None, None
    finally:
        conn.close()

""" END get_committee_daily_by_id """

""" START compile_committee_profile_medians """
def compile_committee_profile_medians(profile_type):
    """
    Returns: dict
        Keys: own_party, opp_party, total
        Each key has a dict storing the median value OR the number of accounts excluded from the median calculation:
            committee_lead
            total_followers
            twt_followers
            ig_followers
            fb_followers
            twt_excluded
            ig_excluded
            fb_excluded
            ig_engagement
            engagement_excluded
            fb_talking_about
            talking_excluded
            total_followers_excluded
            data_date
    """
    cursor, conn = connect_sql()
    
    query = """
        SELECT
            committee_lead,
            total_followers,
            twt_followers,
            ig_followers,
            fb_followers,
            twt_excluded,
            ig_excluded,
            fb_excluded,
            ig_engagement,
            engagement_excluded,
            fb_talking_about,
            talking_excluded,
            total_followers_excluded,
            total_count,
            twt_count,
            ig_count,
            fb_count,
            engagement_count,
            talking_count,
            data_date
        FROM CommitteeMedians
        WHERE data_date = (
            SELECT MAX(data_date) 
            FROM CommitteeMedians
        );
    """
    
    cursor.execute(query)
    records = cursor.fetchall()

    result_dict = {
        'own_party': {},
        'opp_party': {},
        'total': {}
    }

    profile_to_committee_lead = {
        'majority': 'majority',
        'minority': 'minority'
    }
    
    def record_to_dict(record):
        keys = ['committee_lead', 'total_followers', 'twt_followers', 'ig_followers', 'fb_followers',
                'twt_excluded', 'ig_excluded', 'fb_excluded', 'ig_engagement', 'engagement_excluded',
                'fb_talking_about', 'talking_excluded', 'total_followers_excluded', 'total_count', 'twt_count', 'ig_count', 'fb_count', 'engagement_count', 'talking_count', 'data_date']
        return {key: value for key, value in zip(keys, record)}
    
    for record in records:
        committee_lead = record[0]
        if committee_lead == profile_to_committee_lead.get(profile_type):
            result_dict['own_party'] = record_to_dict(record)
        elif committee_lead == 'total':
            result_dict['total'] = record_to_dict(record)
        else:
            result_dict['opp_party'] = record_to_dict(record)

    close_sql(cursor, conn)
    
    return result_dict

""" END compile_committee_profile_medians """


""" START get_committee_counts """
def execute_committee_count_query(cursor, extra_conditions, committee_type):
    base_query = """
        SELECT COUNT(*) FROM Committees 
        WHERE active = 1
        AND committee_lead = ?
        AND NOT (committee_id LIKE 'ADMIN%' OR committee_id LIKE 'TEST%')
    """
    query = base_query + extra_conditions
    try:
        cursor.execute(query, committee_type)
        return cursor.fetchone()[0]
    except Exception as e:
        print(f"Error: {e}")
        return 0


def get_committee_counts(committee_type):
    global conn, cursor
    cursor, conn = connect_sql()

    if committee_type.lower() == 'majority':
        opp_type = 'minority' 
        own_type = 'majority'
    elif committee_type.lower() == 'minority':
        opp_type = 'majority'
        own_type = 'minority'

    opp_counts = {key: execute_committee_count_query(cursor, condition, opp_type) for key, condition in {
        'total': "AND total_followers != 0",
        'twitter': "AND twt_followers != 0",
        'instagram': "AND ig_followers != 0",
        'facebook': "AND fb_followers != 0",
    }.items()}

    own_counts = {key: execute_committee_count_query(cursor, condition, own_type) for key, condition in {
        'total': "AND total_followers != 0",
        'twitter': "AND twt_followers != 0",
        'instagram': "AND ig_followers != 0",
        'facebook': "AND fb_followers != 0",
    }.items()}

    total_counts = {
        'total': own_counts.get('total', 0) + opp_counts.get('total', 0),
        'twitter': own_counts.get('twitter', 0) + opp_counts.get('twitter', 0),
        'instagram':  own_counts.get('instagram', 0) + opp_counts.get('instagram', 0),
        'facebook':  own_counts.get('facebook', 0) + opp_counts.get('facebook', 0)
    }

    try:
        counts = {}
        counts['total'] = total_counts
        counts['own'] = own_counts
        counts['opp'] = opp_counts

        return counts
    except Exception as e:
        print(f"Error retrieving committee counts: {e}")
        return None
    finally:
        conn.close()
""" END get_committee_counts """


""" START get_committee_post_count """
def get_committee_post_count(committee_id):
    query = """
        SELECT  service_name,
                posts
        FROM DailyDataCommittees
        WHERE committee_id = ?
        AND data_date = (SELECT MAX(data_date) FROM DailyDataCommittees)
        AND posts IS NOT Null
    """
    global cursor, conn 
    cursor, conn = connect_sql()

    cursor.execute(query, committee_id)
    results = cursor.fetchall()
    close_sql(cursor, conn)

    count = {'twitter': None, 'instagram': None}
    for service_name, posts in results:
        if service_name == 'twitter':
            count['twitter'] = posts
        elif service_name == 'instagram':
            count['instagram'] = posts

    return count
""" END get_committee_post_count """

""" START get_committee_post_growth """
def parse_date(date_input):
    if isinstance(date_input, datetime):
        return date_input
    elif isinstance(date_input, str):
        for fmt in ['%Y-%m-%d', '%m/%d/%Y']:
            try:
                return datetime.strptime(date_input, fmt)
            except ValueError:
                continue
    raise ValueError(f"Date format for '{date_input}' is not supported.")

def process_committee_post_results(results, input_start_date, input_end_date):
    processed_results = {}
    previous_counts = {}
    reset = {}

    start_date = parse_date(input_start_date)
    end_date = parse_date(input_end_date) - timedelta(days=1)

    for platform, data in results.items():
        if platform not in processed_results:
            processed_results[platform] = {}
            previous_counts[platform] = {}

        sorted_data = sorted(data, key=lambda x: parse_date(x[0]))
        data_dict = {date.strftime('%Y-%m-%d'): posts for date, posts in sorted_data}
        reset[platform] = next(iter(data_dict), None)

        current_date = start_date
        while current_date <= end_date:
            date_str = current_date.strftime('%Y-%m-%d')
            posts = data_dict.get(date_str)

            if posts is None:
                last_date_str = (current_date - timedelta(days=1)).strftime('%Y-%m-%d')
                posts = previous_counts[platform].get(last_date_str, 0)

            previous_post_count = previous_counts[platform].get((current_date - timedelta(days=1)).strftime('%Y-%m-%d'), 0)
            post_change = max(posts - previous_post_count, 0)
            processed_results[platform][date_str] = post_change
            previous_counts[platform][date_str] = posts

            current_date += timedelta(days=1)

    old_dates = {}
    for platform in processed_results:
        if processed_results[platform]:
            oldest_date = min(processed_results[platform], key=lambda d: datetime.strptime(d, '%Y-%m-%d'))
            old_dates[platform] = processed_results[platform][oldest_date]
            processed_results[platform][oldest_date] = 0
    
    for platform, data_date in reset.items():
        if date:
            processed_results[platform][data_date] = 0

    return processed_results, old_dates


def find_committee_post_change(old_dates, new_dates):
    """
    Takes the old and new dates data and calculates the percent change for any platforms present in both.
    """
    result = {}

    def percent_change(old, new):
        if old == 0:
            return "0.00%"
        change = ((new - old) / old) * 100
        formatted_change = "{:.2f}%".format(change)
        return formatted_change

    for platform in old_dates.keys():
        if platform in new_dates:
            change = percent_change(old_dates[platform], new_dates[platform])
            result[platform] = change

    return result

def get_committee_post_growth(committee_id, today_count, start_date=None, end_date=None):
    try:
        social_queries = {}
        twitter, instagram = False, False
        if today_count.get('twitter'):
            twitter = True
            social_queries['twitter'] = "AND service_name = 'twitter'"
        if today_count.get('instagram'):
            instagram = True
            social_queries['instagram'] = "AND service_name = 'instagram'"

        if not (twitter or instagram):
            return {}, {}

        unfiltered_results = {}
        cursor, conn = connect_sql()
        
        for platform_name, platform_query in social_queries.items():
            query = """
                SELECT data_date, posts 
                FROM DailyDataCommittees
                WHERE committee_id = ?
                  AND data_date >= ?
                  AND data_date <= ?
                """ + platform_query

            cursor.execute(query, (committee_id, start_date, end_date))
            results = cursor.fetchall()
            sorted_results = sorted(results, key=lambda x: x[0])
            unfiltered_results[platform_name] = sorted_results

        close_sql(cursor, conn)

        daily_post_counts, old_dates = process_committee_post_results(unfiltered_results, start_date, end_date)
        percent_change = find_post_change(old_dates, today_count)

        return daily_post_counts, percent_change
    except Exception as e:
        print(f"Error retrieving post growth: {e}")
        return {}, {}

""" END get_committee_post_growth """


def compile_committee_dashboard_data(committee_data, cutoff_date, committee_counts, engagement_rate, percent_change, post_count, daily_posts, post_growth, medians, twitter_daily, instagram_daily, facebook_daily):
    return { 
        "committee": committee_data,
        "data_cutoff": cutoff_date,
        "counts": committee_counts,
        "engagement_rate": engagement_rate,
        "changes": percent_change,
        "post_count": post_count,
        "daily_posts": daily_posts,
        "post_growth": post_growth,
        "medians": medians,
        "twitter_daily": twitter_daily,
        "instagram_daily": instagram_daily,
        "facebook_daily": facebook_daily,
        "today": datetime.now().strftime("%B %d, %Y")
    }


def retrieve_committee_dashboard_data(committee_id=None, committee_data=None, start_date=None, end_date=None, profile_type=None):
    if not committee_id or not committee_data:
        print('Error retrieving dashboard data - committee_id not provided.')
        return None 
    
    start_date_simple, end_date_simple = convert_date_range(start_date, end_date)
    
    twitter_daily, instagram_daily, facebook_daily, data_cutoff, engagement_rate = get_committee_daily_by_id(committee_id, committee_type=profile_type, start_date=start_date_simple, end_date=end_date_simple)

    twitter_daily = extend_missing_dates(twitter_daily, start_date=start_date_simple, end_date=end_date_simple)
    instagram_daily = extend_missing_dates(instagram_daily, start_date=start_date_simple, end_date=end_date_simple)
    facebook_daily = extend_missing_dates(facebook_daily, start_date=start_date_simple, end_date=end_date_simple)

    percent_change = get_range_percent_change(twitter_daily, instagram_daily, facebook_daily, start_date=start_date_simple, end_date=end_date_simple)

    if not isinstance(data_cutoff, str): 
        cutoff_date = data_cutoff.strftime("%B %d, %Y") if data_cutoff else "No Data"
    else:
        data_cutoff_dt = datetime.strptime(data_cutoff, "%Y-%m-%d")
        cutoff_date = data_cutoff_dt.strftime("%B %d, %Y")
    
    medians = compile_committee_profile_medians(profile_type)
    counts = get_committee_counts(profile_type)
    post_count = get_committee_post_count(committee_id)
    
    result = get_committee_post_growth(committee_id, post_count, start_date, end_date)
    if result is None: 
        daily_posts, post_growth = None, None 
    else: 
        daily_posts, post_growth = result
    
    data = compile_committee_dashboard_data(committee_data, cutoff_date, counts, engagement_rate, percent_change, post_count, daily_posts, post_growth, medians, twitter_daily, instagram_daily, facebook_daily)

    return data 


def build_oldest_date_query(service_conditions, services, len_services=None):
    services_condition = len_services if len_services is not None else len(services)
    oldest_date_query = f"""
            SELECT TOP 1 data_date FROM DailyDataCommittees
            WHERE committee_id = ?
            AND committee_lead = ? 
            AND ({service_conditions})
            GROUP BY data_date
            HAVING COUNT(DISTINCT service_name) = {services_condition}
            ORDER BY data_date ASC
        """
    return oldest_date_query

def run_oldest_date_query(cursor, service_conditions, services, committee_id, committee_lead, len_services=None):
    oldest_date_query = build_oldest_date_query(service_conditions=service_conditions, services=services, len_services=len_services)
    cursor.execute(oldest_date_query, (committee_id, committee_lead))
    result = cursor.fetchone()
    return result 

def get_committee_cutoff_date(committee_id, committee_lead):
    cursor, conn = connect_sql()
    
    handle_query = """
        SELECT twt_handle, ig_handle, fb_handle FROM Committees WHERE committee_id = ? AND committee_lead = ?
    """
    cursor.execute(handle_query, (committee_id, committee_lead))
    handles = cursor.fetchone()

    services = []
    if handles[0]:
        services.append("service_name = 'twitter'")
    if handles[1]:
        services.append("service_name = 'instagram'")
    if handles[2]:
        services.append("service_name = 'facebook'")
    
    if services:
        service_conditions = ' OR '.join(services)
        result = run_oldest_date_query(cursor=cursor, service_conditions=service_conditions, services=services, committee_id=committee_id, committee_lead=committee_lead)
        if result:
            data_date = result[0]
        else: 
            result = run_oldest_date_query(cursor=cursor, service_conditions=service_conditions, services=services, committee_id=committee_id, committee_lead=committee_lead, len_services=(len(services)-1))
            data_date = result[0] if result else None
    else:
        data_date = None
    
    close_sql(cursor, conn)
    return data_date


def get_committee_profile_by_id(committee_id):
    """
    Retrieves a committee's data by their committee ID (identifier) from the Committees table.

    Parameters:
    - committee_id (varchar): The ID of the committee to display on the profile.

    Returns:
    - (dict): Committee profile data or None if not found.
    """
    global conn, cursor
    cursor, conn = connect_sql()
    
    query = """
        SELECT * FROM Committees 
        WHERE committee_id = ?
        """
    
    try:
        cursor.execute(query, (committee_id))
        data = cursor.fetchone()
        if data:
            columns = [column[0] for column in cursor.description]
            return dict(zip(columns, data))
        else:
            print(f"No data found for committee ID: {committee_id}")
            return None
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        conn.close()   


# if __name__ == "__main__":
#     member_id = 'S001176'
#     # start_date = '2024-04-28'
#     # end_date = '2024-05-28'
#     # start_date_simple, end_date_simple = convert_date_range(start_date, end_date)

#     # twitter_daily, instagram_daily, facebook_daily, data_cutoff, engagement_rate = get_user_daily_by_member_id(member_id, start_date=start_date_simple, end_date=end_date_simple)

#     # if not isinstance(data_cutoff, str): 
#     #     cutoff_date = data_cutoff.strftime("%B %d, %Y") if data_cutoff else "No Data"
#     # else:
#     #     data_cutoff_dt = datetime.strptime(data_cutoff, "%Y-%m-%d")
#     #     cutoff_date = data_cutoff_dt.strftime("%B %d, %Y")
#     # post_count = get_post_count(member_id, cutoff_date)
#     # daily_posts, post_growth = get_post_growth(member_id, post_count, start_date=start_date_simple, end_date=end_date_simple)

#     # user_data = get_user_profile_by_member_id(member_id)
#     # data = retrieve_user_dashboard_data(member_id=member_id, user_data=user_data, start_date=start_date, end_date=end_date)

#     # print(data.get('post_count'))

#     data = compile_profile_medians(member='S001150')
#     print(data)


if __name__ == "__main__":
    data = compile_profile_medians(member='H001095')
    print(data)