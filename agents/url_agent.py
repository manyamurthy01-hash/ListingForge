
from urllib.parse import urlparse


def analyze_url(url):
    """
    Analyze and validate a product URL.
    """

    try:
        parsed_url = urlparse(url)

        if parsed_url.scheme not in ["http", "https"]:
            return {
                "status": "error",
                "message": "Invalid URL. Please enter a valid website URL."
            }

        if not parsed_url.netloc:
            return {
                "status": "error",
                "message": "Website address is missing."
            }

        return {
            "status": "success",
            "domain": parsed_url.netloc,
            "url": url,
            "message": "URL analyzed successfully."
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
