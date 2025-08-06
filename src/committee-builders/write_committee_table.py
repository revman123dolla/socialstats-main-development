import csv
import sys

sys.path.append('src/')

from maps import committee_table_csv_columns, committee_table_clerk_columns, committee_table_yaml_columns, committee_socials_abbreviation_map, committee_party_abbreviation_map

from connections.database import connect_sql, close_sql
from clerk_committee_api import call_clerk_api
from committeeHelpers import parse_csv, parse_yml, retrieve_from_yml

global csv_data, clerk_data, yml_data, cursor, conn

        
def build_from_csv(item):
    """
    Creates table entry for a single row from the Committee CSV. Unfilled values will be filled later from the Clerk API and YML file.
    """
    row_to_write = {}

    for col_name,val in committee_table_csv_columns.items():
        item_value = item.get(val)
        row_to_write[col_name] = item_value

    media_keys = []
    for col_name in committee_socials_abbreviation_map.keys():
        media_keys.append(f"{col_name}_majority")
        media_keys.append(f"{col_name}_minority")
    
    for col_name in media_keys:
        item_value = item.get(col_name)
        row_to_write[col_name] = item_value

    return row_to_write


def build_from_clerk(row):
    """

    """
    global clerk_data

    committee_id = row.get('identifier')
    try:
        clerk_data = call_clerk_api(committee_id)
        # print(clerk_data)

        short_name = clerk_data.get(committee_table_clerk_columns['short_name'])
        row['short_name'] = short_name

        congress_link = clerk_data.get('committeeCongressAffiliation')[0].get('congress')
        congress_num = congress_link[-3:]
        row['congress_num'] = congress_num

    except Exception as e:
        print(f"Error: {e}")

    return row


def build_from_yml(row):
    """

    """
    committee_name = row['name']
    yml_data = retrieve_from_yml(committee_name)

    for col_name,val in committee_table_yaml_columns.items():
        item_value = yml_data.get(val)
        row[col_name] = item_value

    return row


def write_to_table(data_dict):
    global cursor, conn

    columns = ', '.join(data_dict.keys())
    placeholders = ', '.join(['?' for count in range(len(data_dict))])
    query = f"""
        INSERT INTO DimCommittee (
            {columns}
        ) 
        VALUES (
            {placeholders}
        )
        """

    values = tuple(data_dict.values())

    try:
        cursor.execute(query, values)
        conn.commit()
        print(f"Successfully added data for {data_dict['name']} [{data_dict['identifier']}]")
    except Exception as e:
        print(f"Error inserting data: {e}")


def check_if_exists(id):
    global cursor, conn

    query = """
        SELECT COUNT(*) FROM DimCommittee 
        WHERE identifier = ?
    """
    
    try:
        cursor.execute(query, (id,))
        result = cursor.fetchone()

        if result[0] > 0:
            return True
        else:
            return False
    except Exception as e:
        print(f"Error checking if record exists: {e}")
        return False


def compile_and_write():
    """
    Compiles committee data from multiple sources (CSV, YML, Clerk API) and writes to DimCommittee table.

    Builds dictionary where keys:table_column_names and values:value_to_write. Then uses the data in this dictionary to write to the table.
    """
    global cursor, conn, csv_data
    cursor, conn = connect_sql()
    csv_data = parse_csv()

    for item in csv_data:
        row_to_write = build_from_csv(item)
        try:
            row_to_write = build_from_clerk(row_to_write)
        except:
            print(f"Error fetching from Clerk for {row_to_write['name']} [{row_to_write['identifier']}]")
        try:
            row_to_write = build_from_yml(row_to_write)
        except:
            print(f"Error fetching yml data for {row_to_write['name']} [{row_to_write['identifier']}]")

        if not check_if_exists(row_to_write['identifier']):
            write_to_table(row_to_write)
        else:
            print(f"ALERT: {row_to_write['name']} [{row_to_write['identifier']}] already found in table. Skipping...")
            continue

    close_sql(cursor, conn)


def main():
    compile_and_write()


if __name__ == "__main__":
    main()