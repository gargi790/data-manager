"""
===========================================
CONFIGURATION FILE
Lead Processing Tool
===========================================
"""

# ==========================
# INPUT / OUTPUT
# ==========================

# Input Excel file
INPUT_FILE = "Shopify_USA_June_2026.xlsx"

# Output folder
OUTPUT_FOLDER = "output"

# Intermediate cleaned file
CLEANED_FILE = "cleaned_output.xlsx"

# ==========================
# EXCEL SETTINGS
# ==========================

# Column containing website URLs
URL_COLUMN = "domain_url"

# Column containing domain name
DOMAIN_COLUMN = "domain"

# Column containing emails
EMAIL_COLUMN = "emails"

# Maximum rows per output Excel file
MAX_ROWS_PER_FILE = 5000

# ==========================
# THREAD SETTINGS
# ==========================

# Number of concurrent workers
MAX_WORKERS = 20

# ==========================
# HTTP SETTINGS
# ==========================

# Timeout (seconds) for each request
HTTP_TIMEOUT = 5

# Number of retries before marking a website as dead
MAX_RETRIES = 2

# ==========================
# WEBSITE STATUS
# ==========================

# These HTTP status codes indicate the website is reachable
ACTIVE_STATUS_CODES = {
    200,    # OK
    301,    # Permanent Redirect
    302,    # Temporary Redirect
    401,    # Unauthorized
    403,    # Forbidden
    405,    # Method Not Allowed
    429,    # Too Many Requests
    500,    # Internal Server Error
    502,    # Bad Gateway
    503,    # Service Unavailable
    504     # Gateway Timeout
}

# ==========================
# REQUEST HEADERS
# ==========================

# Browser-like User-Agent to reduce bot blocking
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/138.0.0.0 Safari/537.36"
    )
}

# ==========================
# OUTPUT FILE NAMES
# ==========================

ACTIVE_PREFIX = "active_websites"
DEAD_PREFIX = "dead_websites"
REPORT_FILE = "website_report.xlsx"