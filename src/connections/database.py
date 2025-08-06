import os
import pyodbc

from dotenv import load_dotenv

load_dotenv()

SERVER = os.getenv('SERVER_NAME')
DATABASE = os.getenv('DB_NAME')
PORT = os.getenv('DB_PORT')
USERNAME = os.getenv('DB_USER')
PASSWORD = os.getenv('DB_PASS')


def connect_sql():
    """
    Connect to MS SQL Server. Use global variables for cursor and connection (conn). 
    """
    try:
        connection_string = f'DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={SERVER},{PORT};DATABASE={DATABASE};UID={USERNAME};PWD={PASSWORD};'
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()
        # print("Successfully connected to MS SQL Server.")
        return cursor, conn
    except Exception as e:
        print(f"Error connecting to SQL Server: {e}")


def close_sql(cursor, conn):
    """
    Close connection to MS SQL Server.
    """
    cursor.close()
    conn.close()

    # print("\nClosed connection to SQL Server.\n")


if __name__ == "__main__":
    global cursor, conn 

    cursor, conn = connect_sql()

    close_sql(cursor, conn)