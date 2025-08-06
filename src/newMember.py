import os
import pyodbc

from dotenv import load_dotenv
from datetime import date, timedelta

from maps import abbreviations_map, db_map
from connections.database import connect_sql, close_sql

load_dotenv()

conn = None 
cursor = None
    

def assign_primary_avatar(member=None):
    """
    Assigns primary avatar URL for each member. If no member specified, assigns for all members in database. If no source specified, uses Twitter avatar.

    Returns:
        Does not return anything. Modifies DimMember table.
    """
    global cursor, conn

    if member is None:
        query = f"""
            UPDATE DimMember
            SET primary_avatar = 'https://clerk.house.gov/images/members/{member}.jpg'
            WHERE primary_avatar IS NULL;
        """
    else: 
        query = f"""
            UPDATE DimMember
            SET primary_avatar = 'https://clerk.house.gov/images/members/{member}.jpg'
            WHERE primary_avatar IS NULL
            AND member_id IS {member};
        """
    
    cursor.execute(query)
    conn.commit()

    print("Updated primary avatar URL.")


def correct_state_name_and_district():
    """
    Find all instances in the DimMembers table where the state_name ends in 'At-Larg'
    and moves 'At-Large' to district_name while removing it from state_name.
    """
    global cursor, conn

    cursor.execute("""
        UPDATE DimMember
        SET district_name = 'At-Large', 
            state_name = LEFT(state_name, LEN(state_name) - 8) -- 8 characters = ' At-Larg'
        WHERE state_name LIKE '%At-Larg'
    """)
    conn.commit()
    
    print("\nUpdated state_name and district_name in the DimMember table where necessary.")


def check_for_new_members():
    """
    Check if there are any new members in the list from the Clerk API.
    AND check if there are any changes ? 

    Will find new members & find members to mark inactive.
    """
    # If new member found, write to table
    pass


def crosscheck_member_src():
    """
    Will essentially `diff` Clerk API & DimMember table.
    """
    pass


def insert_dim_member(member_id, data):
    """
    Will insert new members into DimMember when called.
    """
    pass


def update_dim_member(member_id):
    """
    Will update values for member when implemented into UI. 
    """
    pass


def run_main():
    """
    Main function that runs all required files. 
    """
    cursor, conn = connect_sql()
    check_for_new_members()
    crosscheck_member_src()
    close_sql(cursor, conn)
    

if __name__ == "__main__":
    run_main()