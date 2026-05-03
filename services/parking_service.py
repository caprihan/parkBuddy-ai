# services/parking_service.py
import requests
from utils.logging import get_logger
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = get_logger(__name__)
session = requests.Session()
# configure retries and keep-alive
adapter = HTTPAdapter(max_retries=Retry(total=3, backoff_factor=0.3))
session.mount("https://", adapter)
session.mount("http://", adapter)


def get_nearby_parking_bays(latitude, longitude, radius=50, limit=20):
    base_url = "https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/on-street-parking-bays/records"
    query = f"kerbsideid is not null and within_distance(location, geom'POINT({longitude} {latitude})', {radius}m)"
    params = {"where": query, "limit": limit}
    response = session.get(base_url, params=params, timeout=2)
    logger.debug(f"Nearby bays API status: {response.status_code}")
    if response.status_code == 200:
        return response.json().get("results", [])
    return []


def get_parking_status(kerbsideid):
    base_url = "https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/on-street-parking-bay-sensors/records"
    params = {"where": f"kerbsideid={kerbsideid}", "limit": 1}
    response = session.get(base_url, params=params, timeout=1)
    logger.debug(f"Status check for bay {kerbsideid}: {response.status_code}")
    if response.status_code == 200:
        results = response.json().get("results", [])
        if results:
            return results[0]
    return None


def get_bulk_parking_status(kerbside_ids):
    """
    Fetch statuses for multiple kerbside IDs in a single API call.
    Returns a dict mapping kerbsideid to status record.
    """
    if not kerbside_ids:
        return {}
    base_url = "https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/on-street-parking-bay-sensors/records"
    ids_str = ",".join(kerbside_ids)
    params = {"where": f"kerbsideid in ({ids_str})", "limit": len(kerbside_ids)}
    response = session.get(base_url, params=params, timeout=2)
    logger.debug(f"Bulk status API status: {response.status_code}")
    if response.status_code == 200:
        results = response.json().get("results", [])
        return {r.get("kerbsideid"): r for r in results}
    return {}
