import requests
import logging
import os

logger = logging.getLogger(__name__)

JSEARCH_BASE_URL = "https://jsearch.p.rapidapi.com"

HEADERS = {
	"x-rapidapi-key": os.getenv("JSEARCH_API_KEY"),
	"x-rapidapi-host": "jsearch.p.rapidapi.com",
	"Content-Type": "application/json"
}

def search_jobs(query, page=1, num_pages=1, date_posted="month",
                country="in", employment_types=None):
    """
    Call JSearch Job Search V2 API.
    Returns raw API response dict or None on failure.
    """
    params = {
        "query": query,
        "page": page,
        "num_pages": num_pages,
        "date_posted": date_posted,
        "country": country,
        "language": "en",
    }
    if employment_types:
        params["employment_types"] = employment_types

    try:
        response = requests.get(
            f"{JSEARCH_BASE_URL}/search",
            headers=HEADERS,
            params=params,
            timeout=15,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"JSearch API error for query '{query}': {e}")
        return None


def get_job_details(job_ids: list):
    """
    Call JSearch Job Details API.
    job_ids: list of jsearch job_id strings (max 20 per call).
    Returns raw API response dict or None on failure.
    """
    if not job_ids:
        return None

    ids_string = ",".join(job_ids[:20])  # max 20 ids per call

    params = {
        "job_id": ids_string,
        "country": "us",
        "language": "en",
    }

    try:
        response = requests.get(
            f"{JSEARCH_BASE_URL}/job-details",
            headers=HEADERS,
            params=params,
            timeout=15,
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"JSearch Job Details API error: {e}")
        return None