import os
import time
import pandas as pd

from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed
)

from checker import check_website
from config import (
    CLEANED_FILE,
    OUTPUT_FOLDER,
    URL_COLUMN,
    MAX_WORKERS,
    ACTIVE_PREFIX,
    DEAD_PREFIX,
    REPORT_FILE,
    MAX_ROWS_PER_FILE
)
# ======================================
# Create Output Folder
# ======================================

os.makedirs(OUTPUT_FOLDER, exist_ok=True)


# ======================================
# Read Excel
# ======================================

from config import CLEANED_FILE

# ======================================
# Read Excel
# ======================================

def read_excel():

    print("\nReading Cleaned Excel...")

    df = pd.read_excel(CLEANED_FILE)

    print(f"Total Records : {len(df)}")

    return df


# ======================================
# Check One Row
# ======================================

def process_row(index, row):
    """
    Process one row from Excel.

    Returns
    -------
    index
    updated_row
    """

    result = check_website(row[URL_COLUMN])

    row = row.copy()

    row["Website Status"] = result["status"]
    row["Reason"] = result["reason"]

    return index, row


# ======================================
# ThreadPool Processing
# ======================================

def check_all_websites(df):

    total = len(df)

    active_rows = []

    dead_rows = []

    completed = 0

    start = time.time()

    print("\nChecking Websites...\n")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:

        futures = {

            executor.submit(
                process_row,
                index,
                row
            ): index

            for index, row in df.iterrows()

        }

        for future in as_completed(futures):

            completed += 1

            index, row = future.result()

            if row["Website Status"] == "Active":

                active_rows.append(row)

            else:

                dead_rows.append(row)

            percent = (completed / total) * 100

            print(
                f"\rProcessed : {completed}/{total}"
                f" | Active : {len(active_rows)}"
                f" | Dead : {len(dead_rows)}"
                f" | {percent:.1f}%",

                end=""
            )

    end = time.time()

    print("\n")

    print("-----------------------------------")
    print(f"Finished in {end-start:.2f} seconds")
    print("-----------------------------------")

    return (
        pd.DataFrame(active_rows),
        pd.DataFrame(dead_rows)
    )
    from config import (
    OUTPUT_FOLDER,
    ACTIVE_PREFIX,
    DEAD_PREFIX,
    REPORT_FILE,
    MAX_ROWS_PER_FILE
)

# ======================================
# Save DataFrame in Multiple Files
# ======================================

def save_dataframe(df, prefix):
    """
    Save DataFrame into multiple Excel files.

    Example:

    active_websites_1.xlsx
    active_websites_2.xlsx
    ...

    Each file contains at most
    MAX_ROWS_PER_FILE rows.
    """

    if df.empty:
        print(f"\nNo records found for {prefix}")
        return

    total_rows = len(df)

    file_no = 1

    for start in range(0, total_rows, MAX_ROWS_PER_FILE):

        end = start + MAX_ROWS_PER_FILE

        chunk = df.iloc[start:end]

        filename = os.path.join(
            OUTPUT_FOLDER,
            f"{prefix}_{file_no}.xlsx"
        )

        chunk.to_excel(filename, index=False)

        print(f"Saved : {filename}")

        file_no += 1


# ======================================
# Generate Summary Report
# ======================================

def generate_report(total, active_df, dead_df, elapsed_time):

    report = pd.DataFrame({

        "Metric": [

            "Total Records",
            "Active Websites",
            "Dead Websites",
            "Processing Time (Seconds)"

        ],

        "Value": [

            total,
            len(active_df),
            len(dead_df),
            round(elapsed_time, 2)

        ]

    })

    report.to_excel(

        os.path.join(
            OUTPUT_FOLDER,
            REPORT_FILE
        ),

        index=False

    )

    print("\nSummary report generated.")


# ======================================
# Main Processing Function
# ======================================
import glob

def clean_output_folder():

    files = glob.glob(os.path.join(OUTPUT_FOLDER, "*.xlsx"))

    for file in files:
        os.remove(file)

    print("Old output files deleted.")
def process_excel():
    clean_output_folder()
    overall_start = time.time()

    # Read Excel

    df = read_excel()

    # Check Websites

    active_df, dead_df = check_all_websites(df)

    # Save Active Websites

    save_dataframe(

        active_df,

        ACTIVE_PREFIX

    )

    # Save Dead Websites

    save_dataframe(

        dead_df,

        DEAD_PREFIX

    )

    # Report

    elapsed = time.time() - overall_start

    generate_report(

        len(df),

        active_df,

        dead_df,

        elapsed

    )

    print("\n====================================")
    print("Processing Completed Successfully")
    print("====================================")