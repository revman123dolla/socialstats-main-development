import pandas as pd
from datetime import datetime, timedelta

from connections.database import connect_sql, close_sql

cursor = conn = None

def post_analysis_difference_corrected():
    thirty_days_ago = datetime.now() - timedelta(days=30)
    thirty_days_ago_str = thirty_days_ago.strftime('%Y-%m-%d')
    today_str = datetime.now().strftime('%Y-%m-%d')

    def fetch_post_counts(query):
        global cursor 
        cursor.execute(query)
        results = cursor.fetchall()
        post_counts = {}
        for row in results:
            key = (row[0], row[1])                          # (name, affiliation)
            if key not in post_counts:
                post_counts[key] = {}
            post_counts[key][row[2]] = row[3]               # service_name: post_count
        return post_counts


    # Query initial and final post counts for members
    member_query_template = """
        SELECT 
            dm.first_name + ' ' + dm.last_name AS name,
            dm.party_affiliation AS affiliation,
            fdd.service_name,
            SUM(fdd.posts) AS post_count
        FROM FactDailyData fdd
        JOIN DimMember dm ON fdd.member_id = dm.member_id
        WHERE fdd.data_date = '{}' AND dm.active = 1
        GROUP BY dm.first_name, dm.last_name, dm.party_affiliation, fdd.service_name
    """
    
    # Query initial and final post counts for committees
    committee_query_template = """
        SELECT 
            c.name,
            c.committee_lead AS affiliation,
            ddc.service_name,
            SUM(ddc.posts) AS post_count
        FROM DailyDataCommittees ddc
        JOIN Committees c ON ddc.committee_id = c.committee_id
        WHERE ddc.data_date = '{}' AND c.active = 1
        GROUP BY c.name, c.committee_lead, ddc.service_name
    """

    global cursor, conn
    cursor, conn = connect_sql()

    initial_member_counts = fetch_post_counts(member_query_template.format(thirty_days_ago_str))
    final_member_counts = fetch_post_counts(member_query_template.format(today_str))

    initial_committee_counts = fetch_post_counts(committee_query_template.format(thirty_days_ago_str))
    final_committee_counts = fetch_post_counts(committee_query_template.format(today_str))

    close_sql(cursor, conn)

    def calculate_differences(initial_counts, final_counts):
        diffs = []
        for key in set(list(initial_counts.keys()) + list(final_counts.keys())):
            name, affiliation = key
            twitter_diff = final_counts.get(key, {}).get('twitter', 0) - initial_counts.get(key, {}).get('twitter', 0)
            instagram_diff = final_counts.get(key, {}).get('instagram', 0) - initial_counts.get(key, {}).get('instagram', 0)
            diffs.append((name, affiliation, twitter_diff, instagram_diff))
        return diffs

    member_diffs = calculate_differences(initial_member_counts, final_member_counts)
    committee_diffs = calculate_differences(initial_committee_counts, final_committee_counts)

    combined_sorted = sorted(member_diffs + committee_diffs, key=lambda x: (x[2] + x[3]), reverse=True)

    columns = ['Name', 'Affiliation', 'Twitter Post Difference', 'Instagram Post Difference']
    data_for_csv = [list(row) for row in combined_sorted]
    
    df = pd.DataFrame(data_for_csv, columns=columns)
    filename = f"post-analysis_{thirty_days_ago_str}_to_{today_str}.csv"
    df.to_csv(filename, index=False)


if __name__ == "__main__":
    post_analysis_difference_corrected()

