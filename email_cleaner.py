import pandas as pd
import re
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

# ==============================
# CONFIGURATION
# ==============================

INPUT_FILE = "Shopify_USA_June_2026.xlsx"
OUTPUT_FILE = "cleaned_output.xlsx"

EMAIL_COLUMN = "emails"
DOMAIN_COLUMN = "domain"

EMAIL_SEPARATOR = r'[,\n;|/:]+'
TIMEOUT = 5          # seconds per request
MAX_WORKERS = 20     # parallel checks


# ==============================
# EMAIL SPLITTER
# ==============================

def split_emails(email_string):
    if pd.isna(email_string):
        return []
    email_string = str(email_string)
    emails = re.split(EMAIL_SEPARATOR, email_string)
    cleaned = []
    for email in emails:
        email = email.strip().lower()
        if email:
            cleaned.append(email)
    return cleaned


# ==============================
# DOMAIN CHECKER
# ==============================

def is_domain_alive(domain):
    """
    Returns True if domain responds with a valid HTTP response.
    Tries https first, falls back to http.
    """
    domain = str(domain).strip().rstrip("/")

    # Strip protocol if already present
    domain = re.sub(r'^https?://', '', domain)

    for scheme in ["https", "http"]:
        try:
            url = f"{scheme}://{domain}"
            response = requests.get(
                url,
                timeout=TIMEOUT,
                allow_redirects=True,
                headers={"User-Agent": "Mozilla/5.0"}
            )
            if response.status_code < 500:
                return True
        except Exception:
            continue

    return False


# ==============================
# MAIN CLEANING FUNCTION
# ==============================

def clean_email_file():

    print("Reading Excel...")
    df = pd.read_excel(INPUT_FILE)

    # ── Step 1: Explode multi-emails into individual rows ──
    rows = []
    for _, row in df.iterrows():
        emails = split_emails(row[EMAIL_COLUMN])
        if not emails:
            continue
        for email in emails:
            new_row = row.copy()
            new_row[EMAIL_COLUMN] = email
            rows.append(new_row)

    exploded_df = pd.DataFrame(rows)

    # ── Step 2: Group by email → list of candidate rows in order ──
    # Each email gets all its domains to try, in original row order
    email_groups = {}
    for _, row in exploded_df.iterrows():
        email = row[EMAIL_COLUMN]
        if email not in email_groups:
            email_groups[email] = []
        email_groups[email].append(row)

    print(f"\nUnique emails found : {len(email_groups)}")

    # ── Step 3: Collect all unique domains to check (avoid re-checking same domain) ──
    all_domains = set()
    for rows_list in email_groups.values():
        for row in rows_list:
            all_domains.add(str(row[DOMAIN_COLUMN]).strip())

    print(f"Unique domains to check : {len(all_domains)}")
    print("Checking domains (parallel)...\n")

    # ── Step 4: Check all domains in parallel ──
    domain_status = {}

    def check(domain):
        result = is_domain_alive(domain)
        return domain, result

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(check, d): d for d in all_domains}
        done = 0
        for future in as_completed(futures):
            domain, alive = future.result()
            domain_status[domain] = alive
            done += 1
            print(f"  [{done}/{len(all_domains)}] {domain} → {'✅ alive' if alive else '❌ dead'}")

    # ── Step 5: For each email, pick first row whose domain is alive ──
    final_rows = []
    dropped = 0

    for email, rows_list in email_groups.items():
        chosen = None
        for row in rows_list:
            domain = str(row[DOMAIN_COLUMN]).strip()
            if domain_status.get(domain, False):
                chosen = row
                break

        if chosen is not None:
            final_rows.append(chosen)
        else:
            dropped += 1  # no live domain found → drop this email

    clean_df = pd.DataFrame(final_rows)
    clean_df.to_excel(OUTPUT_FILE, index=False)

    print(f"\nDone!")
    print(f"Rows before cleaning : {len(df)}")
    print(f"Unique emails found  : {len(email_groups)}")
    print(f"Emails kept (live)   : {len(final_rows)}")
    print(f"Emails dropped (dead): {dropped}")
    print(f"Saved to             : {OUTPUT_FILE}")

    return clean_df


# ==============================
# RUN ONLY WHEN EXECUTED DIRECTLY
# ==============================

if __name__ == "__main__":
    clean_email_file()