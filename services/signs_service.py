# services/signs_service.py
import requests
from utils.logging import get_logger

logger = get_logger(__name__)

def interpret_sign(latitude, longitude, radius=50, limit=20):
    base_url = "https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/on-street-parking-bays/records"
    query = f"kerbsideid is not null and within_distance(location, geom'POINT({longitude} {latitude})', {radius}m)"
    params = {"where": query, "limit": limit}
    response = requests.get(base_url, params=params)
    logger.info(f"Nearby bays API status: {response.status_code}")
    if response.status_code == 200:
        return response.json().get("results", [])
    return []
