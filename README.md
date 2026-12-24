# Reading Activity Tracker

A project that tracks my Kindle reading activity using Python, SQL Server, and Power BI. Skip to the end to view screenshots of the Power BI report.

## Overview

Amazon provides reading activity through CSV exports. This project stores the exported data in a SQL Server database and uses Power BI to track reading statistics over time.

The project uses two datasets:

- **Reading Sessions:** Contains individual reading sessions, including the book title, start and end times, and reading duration.
- **Completed Titles:** Contains information about completed Kindle books and their completion dates.

## Workflow

1. Export the latest Kindle reading data from Amazon.
2. Extract the downloaded ZIP file.
3. Run the Python script and provide the path to the top-level folder extracted from the ZIP file.
4. The script checks the existing database records and identifies new data based on the latest reading session or completed book.
5. New records are inserted into SQL Server with an insertion timestamp.
6. Refresh the Power BI report to view the updated reading statistics.

## Requirements

### Software

- Python 3
- Microsoft SQL Server
- SQL Server Management Studio (SSMS)
- Microsoft ODBC Driver 18 for SQL Server
- Power BI Desktop

### Python packages

Install the required Python packages using:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file contains:

```text
pandas
pyodbc
```

The script also uses Python's built-in `os` and `argparse` modules.

## Setup

### 1. Database configuration

Create a SQL Server database and the two tables used by the script:

- `Kindle.reading-insights-sessions_with_adjustments`
- `Kindle.UserUniqueTitlesCompleted`

The tables must contain the columns expected by the Python script, including `inserted_time` for tracking when records are added.

Update the SQL Server connection string in the Python script with your server and database names:

```python
conn_str = ("DRIVER={ODBC Driver 18 for SQL Server};"
            r"SERVER=SERVER_NAME;"
            "DATABASE=DATABASE_NAME;"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
            )
```

This connection uses Windows Authentication.

### 2. Extract the Amazon data

Download your Kindle reading data export from Amazon and extract the ZIP file.

The script expects the following folder structure to remain unchanged:

```text
Extracted Folder/
└── Kindle.ReadingInsights/
    └── datasets/
        ├── Kindle.reading-insights-sessions_with_adjustments/
        │   └── Kindle.reading-insights-sessions_with_adjustments.csv
        └── Kindle.UserUniqueTitlesCompleted/
            └── Kindle.UserUniqueTitlesCompleted.csv
```

No additional file organization or manual copying is required.

### 3. Run the Python script

Run the script from the terminal and provide the path to the **top-level folder extracted from the ZIP file**, not the `Kindle.ReadingInsights` folder itself.

```bash
python update-reading-data.py "PATH_TO_EXTRACTED_FOLDER"
```

For example:

```bash
python update-reading-data.py "C:\Users\YourName\Downloads\Kindle Export"
```

## Updating the Data

Whenever new Kindle data is available:

1. Export the latest Kindle reading data from Amazon.
2. Extract the new ZIP file.
3. Run the Python script using the path to the newly extracted top-level folder.
4. Refresh the Power BI report.

The script uses the latest dates in the database to identify records to insert. It also excludes reading sessions with missing reading durations and adds an insertion timestamp to newly inserted records.

## Power BI Dashboard

The following screenshots showcase the Power BI report, which tracks reading activity and provides insights into reading habits over time.

### Page 1: Reading Overview Per Month and Week

![Reading Overview](screenshots/Page1.png)

### Page 2: Monthly Summary

![Monthly Activity](screenshots/Page2.png)

### Page 3: Weekly Insights

![Weekly Insights](screenshots/Page3.png)

### Page 4: Session Per Book

![Session Per Book](screenshots/Page4.png)

### Page 5: Drill-Through Functionality

Demonstrates the use of Power BI drill-through to explore detailed reading activity for individual titles.

![Drill-Through](screenshots/DrillThroughDisplay.png)