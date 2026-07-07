import requests
from urllib.parse import urlparse
from requests.exceptions import (
    ConnectionError,
    Timeout,
    SSLError,
    InvalidURL,
    RequestException
)

from config import (
    HTTP_TIMEOUT,
    MAX_RETRIES,
    ACTIVE_STATUS_CODES,
    HEADERS
)


# ======================================
# Ensure URL has protocol
# ======================================

def normalize_url(url):
    """
    Add https:// if protocol is missing.
    """

    if not isinstance(url, str):
        return None

    url = url.strip()

    if not url:
        return None

    parsed = urlparse(url)

    if parsed.scheme:
        return url

    return "https://" + url


# ======================================
# Make HTTP Request
# ======================================

def request_url(url):
    """
    Send request to website.
    Returns:
        requests.Response
    """

    return requests.get(
        url,
        headers=HEADERS,
        timeout=HTTP_TIMEOUT,
        allow_redirects=True,
    )


# ======================================
# Check Website
# ======================================

def check_website(url):
    """
    Returns dictionary

    {
        status : Active/Dead,
        reason : explanation
    }
    """

    url = normalize_url(url)

    if url is None:
        return {
            "status": "Dead",
            "reason": "Invalid URL"
        }

    # ----------------------------------
    # Retry Logic
    # ----------------------------------

    for attempt in range(MAX_RETRIES):

        try:

            response = request_url(url)

            if response.status_code in ACTIVE_STATUS_CODES:

                return {
                    "status": "Active",
                    "reason": f"HTTP {response.status_code}"
                }

            return {
                "status": "Dead",
                "reason": f"HTTP {response.status_code}"
            }

        except Timeout:

            if attempt == MAX_RETRIES - 1:

                return {
                    "status": "Dead",
                    "reason": "Timeout"
                }

        except SSLError:

            # Try HTTP if HTTPS fails

            if url.startswith("https://"):

                try:

                    http_url = url.replace("https://", "http://", 1)

                    response = request_url(http_url)

                    if response.status_code in ACTIVE_STATUS_CODES:

                        return {
                            "status": "Active",
                            "reason": f"HTTP {response.status_code}"
                        }

                except Exception:
                    pass

            return {
                "status": "Dead",
                "reason": "SSL Error"
            }

        except ConnectionError:

            return {
                "status": "Dead",
                "reason": "Connection Failed"
            }

        except InvalidURL:

            return {
                "status": "Dead",
                "reason": "Invalid URL"
            }

        except RequestException:

            return {
                "status": "Dead",
                "reason": "Request Failed"
            }

        except Exception as e:

            return {
                "status": "Dead",
                "reason": str(e)
            }

    return {
        "status": "Dead",
        "reason": "Unknown"
    }