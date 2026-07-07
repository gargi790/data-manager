"""
===========================================
Lead Processing Tool
Author : Gargi
===========================================
"""

import time

from email_cleaner import clean_email_file
from processor import process_excel


def main():

    print("=" * 60)
    print("LEAD PROCESSING TOOL")
    print("=" * 60)

    start = time.time()

    # ---------------------------------------
    # Step 1 : Clean Email File
    # ---------------------------------------

    print("\nStep 1 : Cleaning Emails...\n")

    clean_email_file()

    print("Email Cleaning Completed.\n")

    # ---------------------------------------
    # Step 2 : Website Checking
    # ---------------------------------------

    print("Step 2 : Checking Websites...\n")

    process_excel()

    # ---------------------------------------
    # Finished
    # ---------------------------------------

    total_time = time.time() - start

    print("\n" + "=" * 60)
    print("PROCESS COMPLETED SUCCESSFULLY")
    print("=" * 60)

    print(f"\nTotal Processing Time : {total_time:.2f} seconds")


if __name__ == "__main__":
    main()