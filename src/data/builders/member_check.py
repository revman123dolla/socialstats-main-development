import requests
import yaml

from connections.database import connect_sql, close_sql

from bs4 import BeautifulSoup

global cursor, conn

url = 'https://theunitedstates.io/congress-legislators/legislators-social-media.yaml'


def parse_list():
    response = requests.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')

    soup_string = str(soup).split('- ')

    all_members = []
    for item in soup_string[1:]:
        member = item.split('\n')
        member_data = {}
        representative = False
        senator = False
        for list_val in member:
            if list_val.strip() == 'id:' or list_val.strip() == 'social:' or list_val.strip() == '':
                continue
            stripped_val = list_val.split(': ')

            key = stripped_val[0].strip()

            if key == 'bioguide':
                key = 'id'

            value = stripped_val[1].strip(" '")

            if 'rep' in value.lower()[:3] or 'representative' in value.lower():
                representative = True

            if 'sen' in value.lower()[:3] or 'senator' in value.lower():
                if key != 'youtube_id' and key != 'twitter_id':
                    senator = True
            
            member_data[key] = value

        member_data['Representative'] = representative
        member_data['Senator'] = senator

        all_members.append(member_data)
    
    return all_members


def extract_representatives(data):
    representatives = []
    for member in data:
        if member['Representative'] is True:
            representatives.append(member)

    return representatives


def get_member_ids():
    global cursor, conn 
    cursor, conn = connect_sql()
    query = """
        SELECT member_id FROM DimMember
        WHERE congress_num = 118
        AND active = 1;
        """
    cursor.execute(query)
    response = cursor.fetchall()
    # for item in response:
    #     item = str(item.strip(" '(),"))

    close_sql(cursor, conn)
    return response


def check_existence(members, type='db'):
    db_ids = get_member_ids()
    db_ids_str = str(db_ids)

    found = []
    not_found = []
    length_db = len(db_ids)
    length_mem = len(members)
    if type == 'db':
        for member in members:
            local_id = member['id']
            if local_id in db_ids_str:
                found.append(local_id)
            else:
                not_found.append(local_id)
    elif type == 'site':
        for id in db_ids:
            target_id = str(id).strip("()',")
            target_found = False
            for member in members:
                local_id = member['id']
                if target_id == local_id:
                    found.append(target_id)
                    target_found = True
                    break
            if target_found is False:
                not_found.append(target_id)

    return sorted(found), sorted(not_found)


def main():
    data = parse_list()
    representatives = extract_representatives(data)

    # check if all ids from site are in db ; if not found, the ID exists on the site but is not included in the database
    found_db, not_found_db = check_existence(representatives, 'db')

    # check if all ids from db are listed on site ; if not found, the ID exists in the database but is not listed on the site
    found_site, not_found_site = check_existence(representatives, 'site')

    print(f"\n\nDB\nfound: {len(found_db)} \nnot found: {len(not_found_db)}\n")
    print(f"SITE\nfound: {len(found_site)} \nnot found: {len(not_found_site)}\n")

    print(found_db)
    print(not_found_site)
    print(found_db == found_site)


if __name__ == "__main__":
    main()
