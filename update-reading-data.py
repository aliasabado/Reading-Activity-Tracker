import pandas as pd
import pyodbc
import os
import argparse

def update_session_data(conn_str, full_session_path):

    max_date_query = """SELECT MAX(start_time) AS max_start_time
                        FROM [Kindle.reading-insights-sessions_with_adjustments]"""

    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()

    cursor.execute(max_date_query)
    max_start_time = cursor.fetchone()[0]
    # print(max_start_time)

    # read new data to insert
    session_data = pd.read_csv(full_session_path)
    session_data['start_time_dt'] = pd.to_datetime(session_data['start_time'], format="ISO8601", utc=True)

    new_session_data = session_data[session_data['start_time_dt'] > max_start_time]
    new_session_data = new_session_data[new_session_data['total_reading_milliseconds'].notna()]
    new_session_data["total_reading_milliseconds"] = new_session_data["total_reading_milliseconds"].astype(int)

    insert_query = f"""
                    INSERT INTO [Kindle.reading-insights-sessions_with_adjustments] 
                    (ASIN, end_time, personal_document_id, product_name, reading_marketplace, start_time, total_reading_milliseconds, inserted_time)
                    VALUES (?, ?, ?, ?, ?, ?, ?, SYSDATETIME())
                    """

    data = list(new_session_data.drop(columns=['start_time_dt']).itertuples(index=False, name=None))
    cursor.fast_executemany = True
    cursor.executemany(insert_query, data)

    conn.commit()
    cursor.close()
    conn.close()


def update_completed_titles(conn_str, full_titles_path):

    last_completed_query = """
            SELECT TOP 1
                product_name,
                completed_date
            FROM
            (SELECT 
                asin_date_and_content_type,
                PARSENAME(REPLACE(asin_date_and_content_type, '_', '.'), 3) AS [asin],
                PARSENAME(REPLACE(asin_date_and_content_type, '_', '.'), 2) AS [completed_date],
                PARSENAME(REPLACE(asin_date_and_content_type, '_', '.'), 1) AS [type],
                product_name
            FROM [Kindle.UserUniqueTitlesCompleted]) a
            ORDER BY completed_date desc
            """
    conn = pyodbc.connect(conn_str)
    cursor = conn.cursor()

    cursor.execute(last_completed_query)
    last_book, last_completed_date = cursor.fetchone()

    completed_titles = pd.read_csv(full_titles_path)
    completed_titles['completed_date'] = completed_titles['asin_date_and_content_type'].str.split('_').str[1]
    new_completed_titles = completed_titles[completed_titles['completed_date'] >= last_completed_date]
    new_completed_titles = new_completed_titles[~((new_completed_titles['completed_date'] == last_completed_date) & (new_completed_titles['product_name'] == last_book))]

    insert_book_query = """
                        INSERT INTO [Kindle.UserUniqueTitlesCompleted]
                        (asin_date_and_content_type, personal_document_id, product_name, inserted_time)
                        VALUES (?, ?, ?, SYSDATETIME())
                        """

    data = list(new_completed_titles.drop(columns=['completed_date']).itertuples(index=False, name=None))
    cursor.fast_executemany = True
    cursor.executemany(insert_book_query, data)

    conn.commit()
    cursor.close()
    conn.close()

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
    "root_folder",
    type=str,
    help="Root folder path"
    )
    args = parser.parse_args()
    root_folder = args.root_folder

    READING_SESSION_PATH = r"Kindle.ReadingInsights/datasets/Kindle.reading-insights-sessions_with_adjustments/Kindle.reading-insights-sessions_with_adjustments.csv"
    COMPLETED_BOOK_PATH = r"Kindle.ReadingInsights/datasets/Kindle.UserUniqueTitlesCompleted/Kindle.UserUniqueTitlesCompleted.csv"

    full_session_path = os.path.join(root_folder, READING_SESSION_PATH)
    full_titles_path = os.path.join(root_folder, COMPLETED_BOOK_PATH)

    # SSMS Connection String
    conn_str = ("DRIVER={ODBC Driver 18 for SQL Server};"
                r"SERVER=SERVER_NAME;"
                "DATABASE=DATABASE_NAME;"
                "Trusted_Connection=yes;"
                "TrustServerCertificate=yes;"
                )

    update_session_data(conn_str, full_session_path)
    update_completed_titles(conn_str, full_titles_path)

if __name__ == "__main__":
    main()
