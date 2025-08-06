import os

from dotenv import load_dotenv
from datetime import timedelta, datetime
import datetime as dt

from maps import abbreviations_map, db_map
from connections.database import connect_sql, close_sql

load_dotenv()

conn = None 
cursor = None

ADMINS = os.getenv("ADMIN_LIST")

def get_growth_data(member_id):
    global cursor, conn
    cursor, conn = connect_sql()

    query = """
        WITH RecentDate AS (
            SELECT service_name, MAX(data_date) as max_date
            FROM FactDailyData
            WHERE member_id = ?
            AND service_name IN ('twitter', 'instagram', 'facebook')
            GROUP BY service_name
        )
        SELECT fdd.service_name, ddc.*
        FROM RecentDate rd
        JOIN FactDailyData fdd ON rd.service_name = fdd.service_name AND rd.max_date = fdd.data_date
        JOIN DimDailyChanges ddc ON fdd.daily_id = ddc.daily_id
        WHERE fdd.member_id = ?
        """

    cursor.execute(query, (member_id, member_id))
    columns = [column[0] for column in cursor.description]
    rows = cursor.fetchall()
    results = [dict(zip(columns, row)) for row in rows]

    close_sql(cursor, conn)
    return results


def check_post_exists(post_id):
    """
    Check whether a post with the matching post ID already exists in the database.

    Returns:
    - (bool) True if the post ID exists, else False 
    """
    global cursor, conn
    cursor.execute("SELECT COUNT(*) FROM DimMediaIG WHERE post_id = ?", (post_id))
    return cursor.fetchone()[0] > 0


def check_growth_data_exists(growth_data):
    """
    Check if the growth data exists in the DimDailyChanges table already. Compares every value and returns True if an identical row already exists in the table.

    Returns: 
    - (bool) True if an identical row already exists, else False
    """
    global cursor, conn

    required_keys = [
        'followers_1', 'followers_3', 'followers_7', 'followers_14', 'followers_30',
        'followers_60', 'followers_90', 'followers_180', 'followers_365',
        'media_1', 'media_3', 'media_7', 'media_14', 'media_30',
        'media_60', 'media_90', 'media_180', 'media_365'
    ]

    query = """
    SELECT COUNT(*) 
    FROM DimDailyChanges
    WHERE 
        followers_1 = ? AND
        followers_3 = ? AND
        followers_7 = ? AND
        followers_14 = ? AND
        followers_30 = ? AND
        followers_60 = ? AND
        followers_90 = ? AND
        followers_180 = ? AND
        followers_365 = ? AND
        media_1 = ? AND
        media_3 = ? AND
        media_7 = ? AND
        media_14 = ? AND
        media_30 = ? AND
        media_60 = ? AND
        media_90 = ? AND
        media_180 = ? AND
        media_365 = ?
    """

    data = tuple(growth_data[key] for key in required_keys)

    cursor.execute(query, data)
    result = cursor.fetchone()

    return True if result[0] == 1 else False


def insert_growth_data(growth_data, daily_id):
    """
    Insert the growth data provided as a parameter into the DimDailyChanges table. This data is taken from the SocialBlade API response.
    """
    global cursor, conn

    if not check_growth_data_exists(growth_data):
        cursor.execute("""
            INSERT INTO DimDailyChanges (
                daily_id, followers_1, followers_3, followers_7, followers_14, followers_30, 
                followers_60, followers_90, followers_180, followers_365,
                media_1, media_3, media_7, media_14, media_30, 
                media_60, media_90, media_180, media_365
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            daily_id,
            growth_data['followers_1'], growth_data['followers_3'], growth_data['followers_7'], 
            growth_data['followers_14'], growth_data['followers_30'], growth_data['followers_60'], 
            growth_data['followers_90'], growth_data['followers_180'], growth_data['followers_365'],
            growth_data['media_1'], growth_data['media_3'], growth_data['media_7'], 
            growth_data['media_14'], growth_data['media_30'], growth_data['media_60'], 
            growth_data['media_90'], growth_data['media_180'], growth_data['media_365']
        ))

        cursor.commit()


def find_user_groups(cursor, group):
    query = """
        SELECT dm.member_id, dm.first_name, dm.last_name, ug.name as group_name
        FROM DimUserGroups ug
        INNER JOIN DimMember dm ON ug.member_id = dm.member_id
        WHERE ug.name = ?
        AND dm.active = 1;
    """
    
    results = []
    cursor.execute(query, (group,))
    group_results = cursor.fetchall()
    if group_results:
        for result in group_results:
            result_tuple = tuple(result)
            results.append(result_tuple + (group,))
    
    return results


def find_committee_groups(cursor, group):
    query = """
        SELECT c.committee_id, c.identifier, c.name, c.short_name as group_name, cg.committee_lead
        FROM CommitteeGroups cg
        INNER JOIN Committees c ON cg.committee_id = c.committee_id
        WHERE cg.name = ? AND c.active = 1;
    """
    
    results = []
    results_type = []
    cursor.execute(query, (group,))
    group_results = cursor.fetchall()
    if group_results:
        for result in group_results:
            committee_id, identifier, name, group_name, committee_lead = result
            committee_lead = committee_lead.capitalize()
            results.append((committee_id, identifier, name, group_name, committee_lead))
            results_type.append(committee_lead)
    
    return results, results_type


def lookup_from_groups(groups):
    # iterate list of dicts from graph API response (each dict is a unique user group)
    for group in groups:
        group_name = group.get('displayName')
        if group_name in ADMINS:
            return 'ADMIN', 'ADMIN', 'ADMIN'
    
    global conn, cursor

    cursor, conn = connect_sql()
    results = []
    results_type = 'office'

    all_offices, all_committees = [], []

    for item in groups:
        try:
            group = item.get('displayName', None)
            user_results = find_user_groups(cursor, group)
            if user_results:
                all_offices.extend(user_results)
            committee_results, committee_type = find_committee_groups(cursor, group)
            if committee_results:
                results_type = []
                
                all_committees.extend(committee_results)
                for item in committee_type:
                    results_type.append(item)
        except Exception as e:
            print(f"Error: {e}")

    results.extend(all_offices)
    results.extend(all_committees)

    access_type = 'office' if results_type == 'office' else 'committee'

    if len(all_offices) >= 1 and len(all_committees) >= 1:
        access_type = 'both'

    conn.close()

    if results:
        return results, results_type, access_type
    else:
        print(f"No access groups found for group: {group}")
        return [], None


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
        print(f"Error: {e}")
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
        print(f"Error: {e}")
        return None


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
        print(f"Error: {e}")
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
        print(f"Error: {e}")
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
        print(f"Error: {e}")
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
        print(f"Error: {e}")
        return {}
    finally:
        conn.close()


def get_total_comparison():
    """
    Retrieves the most recent rows with type 'all' from DimComparison.

    Returns:
    - A row containing the total follower counts for all users.
    """
    global cursor, conn
    cursor, conn = connect_sql()

    try:
        query = """
            SELECT TOP 1 * FROM DimComparison
            WHERE type = 'all'
            ORDER BY date DESC;
        """
        cursor.execute(query)
        data = cursor.fetchall()

        if data:
            columns = [column[0] for column in cursor.description]
            data_row = dict(zip(columns, data[0])) if len(data) > 0 else {}
            
            return data_row
        else:
            print("No recent party comparison data found.")
            return {}

    except Exception as e:
        print(f"Error: {e}")
        return {}
    finally:
        conn.close()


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


def get_most_recent_date(cursor, member_id):
    recent_date_query = "SELECT MAX(data_date) FROM FactDailyData WHERE member_id = ?"
    cursor.execute(recent_date_query, (member_id,))
    return cursor.fetchone()[0]


def fetch_member_data(cursor, member_id, oldest_date, most_recent_date):
    data_query = """
        SELECT * FROM FactDailyData
        WHERE member_id = ? AND data_date BETWEEN ? AND ?
    """
    return execute_sql_query(cursor, data_query, (member_id, oldest_date, most_recent_date))


def process_member_data(rows):
    if not rows:
        return None, None, None

    columns = [column[0] for column in cursor.description]
    daily_data = [dict(zip(columns, row)) for row in rows]

    twt_data, ig_data, fb_data = manage_daily_data(daily_data)
    return twt_data, ig_data, fb_data


def get_user_daily_by_member_id(member_id, num_days=30):
    global conn, cursor
    cursor, conn = connect_sql()
    
    try:
        most_recent_date = get_most_recent_date(cursor, member_id)
        if most_recent_date:
            oldest_date_in_range = most_recent_date - timedelta(days=num_days)

            rows = fetch_member_data(cursor, member_id, oldest_date_in_range, most_recent_date)
            twt_data, ig_data, fb_data = process_member_data(rows)

            most_recent_engagement_rate = ig_data[-1]['engagement_rate'] if ig_data else None
            date_engagement_rate = ig_data[-1]['data_date'] if ig_data else None
            engagement_rate = {"er_rate": most_recent_engagement_rate, "er_date": date_engagement_rate}

            return twt_data, ig_data, fb_data, oldest_date_in_range, engagement_rate
        
        else:
            print(f"No data available for member ID: {member_id}")
            return None, None, None, None, None
    except Exception as e:
        print(f"Error: {e}")
        return None, None, None, None, None
    finally:
        conn.close()


def build_query_top_users(service, num_users=None):
    rank_col = 'rank'
    if service != 'all':
        rank_col += f'_{service}'
    follower_cols = ', current_twt, current_ig, current_fb, total_followers'

    top_clause = f"TOP ({num_users})" if num_users is not None else ""

    return f"""
        SELECT {top_clause}
            member_id,
            first_name,
            last_name,
            state_name,
            district_name,
            party_affiliation, 
            site_url,
            primary_avatar,
            {rank_col}{follower_cols}
        FROM DimMember
        WHERE active = 1
        ORDER BY {rank_col} ASC;
    """


def get_top_user_following(data):
    for member in data:
        member['twitter_followers'] = member.get('current_twt', 0)
        member['instagram_followers'] = member.get('current_ig', 0)
        member['facebook_followers'] = member.get('current_fb', 0)
        member['total_followers'] = member.get('total_followers', 0)

    return data


def get_user_data(num_users, service):
    """
    Get the top {num_users} for all 3 platforms and 'all'. Uses pre-calculated ranks in DimMember table. 
    Uses db_map from maps.py to iterate over tracked platforms. To add a new platform, modify the table columns and maps.py keys/values.
    
    Returns:
    - (dict) containing {num_users} top_users for: all, twitter, instagram, facebook
    """
    global conn, cursor

    query = build_query_top_users(db_map[service], num_users)
    cursor.execute(query)
    columns = cursor.description
    result = []
    for value in cursor.fetchall():
        hold = {}
        for (index, column) in enumerate(value):
            hold[columns[index][0]] = column
        result.append(hold)
    return result


def get_top_users(num_users=None, service='all'):
    global cursor, conn
    cursor, conn = connect_sql()

    user_data = get_user_data(num_users, service)
    final_data = get_top_user_following(user_data)

    close_sql(cursor, conn)
    
    return final_data


def build_query_top_committees(service, num_committees=None):
    rank_col = 'total_rank'
    if service != 'all':
        service_abbr = abbreviations_map.get(service, '')
        rank_col = f'{service_abbr}_followers'
    else:
        rank_col = 'total_followers'
    
    top_clause = f"TOP ({num_committees})" if num_committees is not None else ""

    return f"""
        SELECT {top_clause}
            committee_id,
            name,
            short_name,
            identifier,
            committee_lead,
            active,
            congress_num,
            committee_type,
            url,
            total_followers,
            twt_followers,
            ig_followers,
            fb_followers
        FROM Committees
        WHERE {rank_col} IS NOT NULL 
        AND active = 1
        ORDER BY {rank_col} DESC;
    """


def get_top_committee_following(data):
    for committee in data:
        committee['twitter_followers'] = committee.get('twt_followers', 0)
        committee['instagram_followers'] = committee.get('ig_followers', 0)
        committee['facebook_followers'] = committee.get('fb_followers', 0)
        committee['total_followers'] = committee.get('total_followers', 0)

    return data


def get_committee_data(num_committees, service):
    """
    Get the top {num_committees} for all 3 platforms and 'all'. Uses pre-calculated ranks in Committees table. 
    
    Returns:
    - (dict) containing {num_committees} top_committees for: all, twitter, instagram, facebook
    """
    global conn, cursor

    query = build_query_top_committees(service, num_committees)
    cursor.execute(query)
    columns = cursor.description
    result = []
    for value in cursor.fetchall():
        hold = {}
        for (index, column) in enumerate(value):
            hold[columns[index][0]] = column
        result.append(hold)
    return result


def get_top_committees(num_committees=None, service='all'):
    global cursor, conn
    cursor, conn = connect_sql()

    committee_data = get_committee_data(num_committees, service)
    final_data = get_top_committee_following(committee_data)

    close_sql(cursor, conn)
    
    return final_data


def get_top_entities(limit=None):
    """
    Used for admin leadership view page.
    """
    top_users = get_top_users()
    top_committees = get_top_committees()

    all_entities = top_users + top_committees

    sorted_entities = sorted(
        all_entities,
        key=lambda x: (
            -(x.get('total_followers') or 0),
            x.get('last_name', '').lower()
        )
    )

    # assign ranks based on order of sorted combined data
    for idx, entity in enumerate(sorted_entities):
        entity['table_rank'] = idx + 1

    if limit is not None:
        return sorted_entities[:limit]
    else:
        return sorted_entities


def get_top_ranked(limit=100, service='all'):
    top_users = get_top_users()
    top_committees = get_top_committees()

    for user in top_users:
        user['twt_followers'] = user.get('twitter_followers', 0) if user.get('twitter_followers') is not None else 0
        user['ig_followers'] = user.get('instagram_followers', 0) if user.get('instagram_followers') is not None else 0
        user['fb_followers'] = user.get('facebook_followers', 0) if user.get('facebook_followers') is not None else 0
        user['total_followers'] = user.get('total_followers', 0) or (user['twt_followers'] + user['ig_followers'] + user['fb_followers'])
    combined_entities = top_users + top_committees

    if service == 'all':
        sort_key = 'total_followers'
    elif service == 'twitter':
        sort_key = 'twt_followers'
    elif service == 'instagram':
        sort_key = 'ig_followers'
    elif service == 'facebook':
        sort_key = 'fb_followers'
    else:
        raise ValueError(f"Unsupported service: {service}")

    sorted_entities = sorted(combined_entities, key=lambda x: int(x.get(sort_key) or 0), reverse=True)

    if limit is not None:
        sorted_entities = sorted_entities[:limit]

    return sorted_entities


def update_member_ranks_total():
    global cursor, conn
    cursor, conn = connect_sql()

    try:
        cursor.execute("""
            SELECT 
                member_id,
                total_followers
            FROM DimMember
            WHERE active = 1
            AND congress_num = 118
            ORDER BY total_followers DESC
        """)
        results = cursor.fetchall()

        for rank, row in enumerate(results, start=1):
            member_id = row.member_id
            cursor.execute(""" 
                UPDATE DimMember
                SET rank = ?
                WHERE member_id = ?
            """, (rank, member_id))
        conn.commit()
    except Exception as e:
        print(f"Error: {e}")
        return None 
    finally:
        close_sql(cursor, conn)


def update_member_rank(cursor, service, rank, member_id):
    update_query = f"""
        UPDATE DimMember
        SET rank_{abbreviations_map[service]} = ?
        WHERE member_id = ?
    """
    cursor.execute(update_query, (rank, member_id))


def get_member_followers(cursor, service):
    fetch_query = f"""
        SELECT member_id, {f'current_{abbreviations_map[service]}'} as followers
        FROM DimMember
        WHERE active = 1 AND congress_num = 118
        ORDER BY member_id
    """
    results = execute_sql_query(cursor, fetch_query)
    return {row.member_id: (row.followers or 0) for row in results}


def sort_members_by_followers(members):
    return sorted(members.items(), key=lambda x: x[1], reverse=True)


def update_member_ranks_platform():
    global cursor, conn
    cursor, conn = connect_sql()

    try:
        for service in abbreviations_map.keys():
            members = get_member_followers(cursor, service)
            sorted_members = sort_members_by_followers(members)

            for rank, (member_id, _) in enumerate(sorted_members, start=1):
                update_member_rank(cursor, service, rank, member_id)
            conn.commit()
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()
    finally:
        close_sql(cursor, conn)


def update_member_ranks():
    update_member_ranks_total()
    update_member_ranks_platform()


def calculate_totals(row):
    platform_followers = {
        'twitter': row.current_twt_followers or 0,
        'instagram': row.current_ig_followers or 0,
        'facebook': row.current_fb_followers or 0,
    }
    total_followers = sum(platform_followers.values())
    total_following = sum([row.current_twt_following or 0, row.current_ig_following or 0, row.current_fb_following or 0])
    max_platform = max(platform_followers, key=platform_followers.get)
    return total_followers, total_following, max_platform


def update_member_data(cursor, row, total_following, total_followers, max_platform):
    sql_update = """
        UPDATE DimMember
        SET current_twt = ?,
            current_ig = ?,
            current_fb = ?,
            total_following = ?,
            total_followers = ?,
            max_platform = ?
        WHERE member_id = ?
    """
    cursor.execute(sql_update, (row.current_twt_followers, row.current_ig_followers, row.current_fb_followers, total_following, total_followers, max_platform, row.member_id))


def daily_member_update():
    global cursor, conn
    cursor, conn = connect_sql()

    sql_fetch = """
        SELECT f.member_id,
            MAX(CASE WHEN f.service_name = 'twitter' THEN f.followers END) AS current_twt_followers,
            MAX(CASE WHEN f.service_name = 'instagram' THEN f.followers END) AS current_ig_followers,
            MAX(CASE WHEN f.service_name = 'facebook' THEN f.followers END) AS current_fb_followers,
            MAX(CASE WHEN f.service_name = 'twitter' THEN f.following END) AS current_twt_following,
            MAX(CASE WHEN f.service_name = 'instagram' THEN f.following END) AS current_ig_following,
            MAX(CASE WHEN f.service_name = 'facebook' THEN f.following END) AS current_fb_following,
            MAX(f.data_date) AS most_recent_date
        FROM FactDailyData f
        GROUP BY f.member_id
        HAVING MAX(f.data_date) = (SELECT MAX(data_date) FROM FactDailyData f2 WHERE f2.member_id = f.member_id)
    """

    cursor.execute(sql_fetch)
    rows = cursor.fetchall()

    for row in rows:
        total_followers, total_following, max_platform = calculate_totals(row)
        update_member_data(cursor, row, total_following, total_followers, max_platform)

    conn.commit()
    close_sql(cursor, conn)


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
        if date_dict is not None: 
            condition_date = date_dict[service_key]

        for item in service:
            if item['data_date'].date() == condition_date:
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
        - 
    """
    recent_data, cutoff_data = None, None

    for item in service_data:
        if item['data_date'].date() == recent_target_date:
            recent_data = item
        elif item['data_date'].date() == cutoff_target_date:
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


def initialize_dates_percent_change(date_start=None, date_cutoff_limit=None):
    """
    Initializes dates for use in percent change calculation depending on the two parameters passed in. 

    Returns calculated dates
    """
    recent = dt.date.today() if date_start is None else date_start
    cutoff = recent - dt.timedelta(days=30) if date_cutoff_limit is None else recent - dt.timedelta(days=date_cutoff_limit)

    return recent, cutoff 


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

def get_range_percent_change(twitter=None, instagram=None, facebook=None, date_start=None, date_cutoff_limit=None):
    """
    Used for both committee and member percent change. Calculates the percent change for the date range (date_start-date_cutoff_limit) for each platform that contains data. Also calculates the total percent change between the total follower/following/post count for the provided platforms.

    Returns:
        - percent_changes (dict): a dict where each key is a service_name or 'total' and the values are the followers, following, and post count percent change over time. Also includes a key 'total' where the value is the percent change for all platforms provided with non-null data values. Percent change values are formatted as strings, rounded to 2 decimals, and contain a percent sign for immediate use on the app dashboard (aka no add'l formatting required). 
    """
    if not twitter and not instagram and not facebook: 
        return None

    # Initialize used variables
    recent, cutoff = initialize_dates_percent_change(date_start, date_cutoff_limit)
    queried_recent_dates, percent_changes = {}, {}
    services_data = [twitter, instagram, facebook]          # Actual data remains unchanged, but compiled into one list to easily pass to other functions

    percent_changes, queried_recent_dates = calculate_platform_changes(services_data, recent, cutoff, percent_changes, queried_recent_dates)
    percent_changes['total'] = calculate_total_percent_change(services_data, recent, cutoff, queried_recent_dates)

    return percent_changes


def calculate_daily_percent_change(data_list):
    """
    Calculate the percent change from one day to the next.

    Returns:
        - percent_changes (dict): dict containing the 'date' and 'percent_change' value for each item in the list passed as a parameter
            >> returns empty list if absent or insufficient (len) data provided
    """
    percent_changes = []
    if len(data_list) <= 1: 
        return percent_changes 
    for i in range(0, len(data_list)):
        prev_data = data_list[i - 1]
        curr_data = data_list[i]
        if prev_data['data_date'].date() == curr_data['data_date'].date() or prev_data['followers'] == 0:
            continue
        percent_change = (curr_data['followers'] - prev_data['followers']) / prev_data['followers'] * 100
        rounded_percent_change = round(percent_change, 2)
        percent_changes.append({
            'date': curr_data['data_date'],
            'percent_change': rounded_percent_change
        })
    return percent_changes


def get_daily_percent_change(twitter, instagram, facebook):
    """
    Handles calculating the percent change for each tracked platform.

    Returns the calculated change for each platform
    """
    twitter_changes = calculate_daily_percent_change(twitter)
    instagram_changes = calculate_daily_percent_change(instagram)
    facebook_changes = calculate_daily_percent_change(facebook)
    
    return twitter_changes, instagram_changes, facebook_changes


def extend_missing_dates(data):
    if data is None or len(data) == 0:
        return data
    
    data.sort(key=lambda x: x['data_date'])

    filled_data = []

    for i in range(len(data)):
        filled_data.append(data[i])

        if i < len(data) - 1:
            current_date = data[i]['data_date']
            next_date = data[i + 1]['data_date']

            days_diff = (next_date - current_date).days

            if days_diff > 1:
                for j in range(1, days_diff):
                    new_date = current_date + timedelta(days=j)
                    new_entry = data[i].copy()
                    new_entry['data_date'] = new_date
                    filled_data.append(new_entry)

    return filled_data


def calculate_median(data, type=None):
    non_zero_floats = [float(item[0]) for item in data if item[0] is not None and float(item[0]) != 0]

    excluded_zeros_count = len(data) - len(non_zero_floats)

    non_zero_floats.sort()
    n = len(non_zero_floats)
    
    if n % 2 == 0:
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
            WHERE FactDailyData.data_date = (SELECT MAX(data_date) FROM FactDailyData)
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
            WHERE data_date = (SELECT MAX(data_date) FROM FactDailyData)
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

    global cursor, conn 
    cursor, conn = connect_sql()
    
    cursor.execute(query)
    data = cursor.fetchall()

    close_sql(cursor, conn)

    if not data:
        return None, None
    
    median, exluded = calculate_median(data, type)

    return median, exluded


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


def get_post_count(member_id):
    query = """
        SELECT  service_name,
                posts
        FROM FactDailyData
        WHERE member_id = ?
        AND data_date = (SELECT MAX(data_date) FROM FactDailyData)
        AND posts IS NOT Null
    """
    global cursor, conn 
    cursor, conn = connect_sql()

    cursor.execute(query, member_id)
    results = cursor.fetchall()
    close_sql(cursor, conn)

    count = {'twitter': None, 'instagram': None}
    for service_name, posts in results:
        if service_name == 'twitter':
            count['twitter'] = posts
        elif service_name == 'instagram':
            count['instagram'] = posts

    return count


def process_post_results(results):
    """
    Starts with 31 days ago, builds up results with daily change, then removes 31st day so only the daily change remains.
    """
    processed_results = {}
    previous_counts = {}

    for platform, data in results.items():
        if platform not in processed_results:
            processed_results[platform] = {}
            previous_counts[platform] = {}

        for date, posts in data:
            date_str = date.strftime('%m-%d-%Y')
            previous_date = (date - timedelta(days=1)).strftime('%m-%d-%Y')

            previous_post_count = previous_counts[platform].get(previous_date, 0)
            post_change = posts - previous_post_count
            processed_results[platform][date_str] = post_change

            previous_counts[platform][date_str] = posts

    old_dates = {}
    for platform in processed_results:
        if processed_results[platform]:
            oldest_date = min(processed_results[platform], key=lambda d: datetime.strptime(d, '%m-%d-%Y'))
            old_dates[platform] = processed_results[platform][oldest_date]
            del processed_results[platform][oldest_date]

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


def get_post_growth(member, today_count, num_days=31):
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
        
        day_endcap = datetime.now() - timedelta(days=num_days)
        today = datetime.now() 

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

            cursor.execute(query, member, day_endcap, today)
            results = cursor.fetchall()

            sorted_results = sorted(results, key=lambda x: x[0])
            unfiltered_results[platform_name] = sorted_results

        close_sql(cursor, conn)

        daily_post_counts, old_dates = process_post_results(unfiltered_results)

        percent_change = find_post_change(old_dates, today_count)

        return daily_post_counts, percent_change
    except Exception as e:
        print(f"Error retrieving post growth: {e}")


def get_committee_profile_by_id(committee_id, profile_type):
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
        AND committee_lead = ?;
        """
    
    try:
        cursor.execute(query, (committee_id, profile_type))
        data = cursor.fetchone()
        if data:
            columns = [column[0] for column in cursor.description]
            return dict(zip(columns, data))
        else:
            print(f"No data found for committee ID: {committee_id}, {profile_type}")
            return None
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        conn.close()   


def split_committee_data(data):
    """
    Takes result of querying Committees table and splits into basic committee identity, majority, and minority.
    """
    identity, majority, minority = {}, {}, {}

    identity['identifier'] = data.get('identifier', None)
    identity['committee_id'] = data.get('committee_id', None)
    identity['name'] = data.get('name', None)
    identity['short_name'] = data.get('short_name', None)
    identity['committee_type'] = data.get('committee_type', None)
    identity['jurisdiction'] = data.get('jurisdiction', None)
    identity['total_followers'] = data.get('total_committee_followers', None)
    identity['total_following'] = data.get('total_committee_following', None)
    identity['date_updated'] = data.get('date_updated', None)
    identity['rank'] = data.get('total_rank', None)

    for type in ['majority', 'minority']:
        building = {}
        building['data_type'] = type
        building['banner'] = data.get(f'{type}_banner', None)
        building['twt_handle'] = data.get(f'twitter_{type}', '')
        building['ig_handle'] = data.get(f'instagram_{type}', '')
        building['fb_handle'] = data.get(f'facebook_{type}', '')
        building['yt_handle'] = data.get(f'youtube_{type}', '')
        building['twt_followers'] = data.get(f'{type}_twt_followers', None)
        building['ig_followers'] = data.get(f'{type}_ig_followers', None)
        building['fb_followers'] = data.get(f'{type}_fb_followers', None)
        building['twt_following'] = data.get(f'{type}_twt_following', None)
        building['ig_following'] = data.get(f'{type}_ig_following', None)
        building['fb_following'] = data.get(f'{type}_fb_following', None)
        building['total_followers'] = data.get(f'{type}_total_followers', None)
        building['total_following'] = data.get(f'{type}_total_following', None)
        building['talking_about'] = data.get(f'{type}_talking_about', None)
        building['rank'] = data.get(f'{type}_total_rank', None)         # maj/min_total_rank determined by maj/min_total_followers
        building['twt_rank'] = data.get(f'{type}_rank_twt', None)
        building['ig_rank'] = data.get(f'{type}_rank_ig', None)
        building['fb_rank'] = data.get(f'{type}_rank_fb', None)
        
        if type == 'majority':
            majority = building
            majority['url'] = data.get('url', None)
        else:
            minority = building
            minority['url'] = data.get('minority_url', None)

    return identity, majority, minority


def get_most_recent_committee_date(cursor, committee_id):
    recent_date_query = "SELECT MAX(data_date) FROM DailyDataCommittees WHERE committee_id = ?"
    cursor.execute(recent_date_query, (committee_id,))
    return cursor.fetchone()[0]


def fetch_committee_data(cursor, committee_id, committee_type, oldest_date, most_recent_date):
    data_query = """
        SELECT * FROM DailyDataCommittees
        WHERE committee_id = ? 
        AND committee_lead = ?
        AND data_date BETWEEN ? AND ?
    """
    return execute_sql_query(cursor, data_query, (committee_id, committee_type, oldest_date, most_recent_date))


def process_committee_data(rows):
    if not rows:
        return None, None, None

    columns = [column[0] for column in cursor.description]
    daily_data = [dict(zip(columns, row)) for row in rows]

    twt_data, ig_data, fb_data = manage_daily_data(daily_data)
    return twt_data, ig_data, fb_data


def get_committee_daily_by_id(committee_id, committee_type, num_days=30):
    
    global conn, cursor
    cursor, conn = connect_sql()

    try:
        most_recent_date = get_most_recent_committee_date(cursor, committee_id)
        if most_recent_date:
            oldest_date_in_range = most_recent_date - timedelta(days=num_days)

            rows = fetch_committee_data(cursor, committee_id, committee_type, oldest_date_in_range, most_recent_date)
            twt_data, ig_data, fb_data = process_committee_data(rows)

            most_recent_engagement_rate = ig_data[-1]['engagement_rate'] if ig_data else None
            date_engagement_rate = ig_data[-1]['data_date'] if ig_data else None
            engagement_rate = {"er_rate": most_recent_engagement_rate, "er_date": date_engagement_rate}

            return twt_data, ig_data, fb_data, oldest_date_in_range, engagement_rate
        
        else:
            print(f"No data available for Committee ID: {id}")
            return None, None, None, None, None
    except Exception as e:
        print(f"Error: {e}")
        return None, None, None, None, None
    finally:
        conn.close()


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
            fb)excluded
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


def process_committee_post_results(results):
    """
    Starts with 31 days ago, builds up results with daily change, then removes 31st day so only the daily change remains.
    """
    processed_results = {}
    previous_counts = {}

    for platform, data in results.items():
        if platform not in processed_results:
            processed_results[platform] = {}
            previous_counts[platform] = {}

        for date, posts in data:
            date_str = date.strftime('%m-%d-%Y')
            previous_date = (date - timedelta(days=1)).strftime('%m-%d-%Y')

            previous_post_count = previous_counts[platform].get(previous_date, 0)
            post_change = posts - previous_post_count
            processed_results[platform][date_str] = post_change

            previous_counts[platform][date_str] = posts

    old_dates = {}
    for platform in processed_results:
        if processed_results[platform]:
            oldest_date = min(processed_results[platform], key=lambda d: datetime.strptime(d, '%m-%d-%Y'))
            old_dates[platform] = processed_results[platform][oldest_date]
            del processed_results[platform][oldest_date]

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


def get_committee_post_growth(committee_id, today_count, num_days=31):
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
        
        day_endcap = datetime.now() - timedelta(days=num_days)
        today = datetime.now() 

        unfiltered_results = {}

        if twitter is False and instagram is False:
            return None
        
        global cursor, conn 
        cursor, conn = connect_sql()
        for platform_name, platform_query in social_queries.items():
            query = f"""
                SELECT  data_date,
                        posts 
                FROM DailyDataCommittees
                WHERE committee_id = ?
                AND data_date >= ?
                AND data_date <= ?
                {platform_query}
            """

            cursor.execute(query, committee_id, day_endcap, today)
            results = cursor.fetchall()

            sorted_results = sorted(results, key=lambda x: x[0])
            unfiltered_results[platform_name] = sorted_results

        close_sql(cursor, conn)

        daily_post_counts, old_dates = process_committee_post_results(unfiltered_results)

        percent_change = find_committee_post_change(old_dates, today_count)

        return daily_post_counts, percent_change
    
    except Exception as e:
        print(f"Error retrieving post growth: {e}")

# if __name__ == "__main__":
#     results = get_top_entities()
    
#     for item in results: 
#         print(item.get('table_rank', None), ' - ', item.get('last_name', None))