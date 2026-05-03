# routes/parking.py comment
from flask import Blueprint, request, jsonify
from services.auth_service import require_auth
from services.parking_service import (
    get_nearby_parking_bays,
    get_parking_status,
    get_bulk_parking_status,
)
from datetime import datetime, timezone
from utils.logging import get_logger

logger = get_logger(__name__)
parking_bp = Blueprint("parking", __name__, url_prefix="/parking")


@parking_bp.route("/empty-bays")
@require_auth
def empty_bays():
    """
    Retrieve Empty Parking Bays
    ---
    parameters:
      - name: lat
        in: query
        type: number
        required: true
        description: Latitude of the location.
      - name: lon
        in: query
        type: number
        required: true
        description: Longitude of the location.
      - name: radius
        in: query
        type: number
        required: false
        default: 50
        description: Search radius in meters (default is 50).
    responses:
      200:
        description: A list of empty parking bays.
        examples:
          application/json: [{"kerbsideid": "21753", "location": {"lat": -37.84, "lon": 144.98}}]
      400:
        description: Invalid or missing parameters.
    """
    try:
        lat = float(request.args.get("lat"))
        lon = float(request.args.get("lon"))
        radius = float(request.args.get("radius", 50))
    except (TypeError, ValueError):
        return jsonify(
            {"error": "Invalid or missing 'lat', 'lon', or 'radius' parameter"}
        ), 400


    logger.debug(f"Searching for empty bays near ({lat}, {lon}) within {radius}m")
    bays = get_nearby_parking_bays(lat, lon, radius=radius)
    empty = []

    for bay in bays:
        kerbsideid = bay.get("kerbsideid")
        if kerbsideid:
            status_data = get_parking_status(kerbsideid)
            if status_data and status_data.get("status_description") == "Unoccupied":
                empty.append(
                    {
                        "kerbsideid": kerbsideid,
                        "location": status_data.get("location"),
                        "googleMapsLoc": "Location: [Google Maps](https://www.google.com/maps/search/?api=1&query="
                        + status_data.get("location").get("lat")
                        + ","
                        + status_data.get("location").get("lon")
                        + ")\n",
                    }
                )

    logger.debug(f"Found {len(empty)} empty bays")
    return jsonify(empty)


@parking_bp.route("/status/<kerbsideid>")
@require_auth
def parking_status(kerbsideid):
    """
    Get Parking Bay Status
    ---
    parameters:
      - name: kerbsideid
        in: path
        type: string
        required: true
        description: The ID of the parking bay.
    responses:
      200:
        description: Parking bay status.
        examples:
          application/json: {"kerbsideid": "21753", "status_description": "Unoccupied"}
      204:
        description: No data found for the given kerbside ID.
    """
    data = get_parking_status(kerbsideid)
    if data:
        return jsonify(data)
    else:
        return jsonify({"error": "No data found for this kerbside ID"}), 204


@parking_bp.route("/search")
@require_auth
def search_parking_cli_style():
    """
    Search Parking Bays (JSON Response)
    ---
    parameters:
      - name: lat
        in: query
        type: number
        required: true
        description: Latitude of the location.
      - name: lon
        in: query
        type: number
        required: true
        description: Longitude of the location.
      - name: radius
        in: query
        type: number
        required: false
        default: 50
        description: Search radius in meters (default is 50).
    responses:
      200:
        description: JSON object containing search summary, radius, timestamp, and details of available bays.
        examples:
          application/json: |
            {
              "Summary": "Search complete. 2 free bays found",
              "SearchRadius": 50,
              "SearchTime": "2025-06-05T08:43:19Z",
              "AvailableBayDetails": [
                {
                  "kerbsideID": "62060",
                  "location": {"lat": -37.81604530750404, "lon": 144.9649264513069},
                  "GoogleMapsLink": "https://www.google.com/maps/search/?api=1&query=-37.81604530750404,144.9649264513069"
                },
                {
                  "kerbsideID": "63011",
                  "location": {"lat": -37.815287626783736, "lon": 144.96330614662787},
                  "GoogleMapsLink": "https://www.google.com/maps/search/?api=1&query=-37.815287626783736,144.96330614662787"
                }
              ]
            }
      400:
        description: Invalid or missing parameters.
    """
    # parse and validate parameters
    try:
        lat = float(request.args.get("lat"))
        lon = float(request.args.get("lon"))
        radius = float(request.args.get("radius", 50))
    except (TypeError, ValueError):
        return jsonify(
            {"error": "Invalid or missing 'lat', 'lon', or 'radius' parameter"}
        ), 400

    bays = get_nearby_parking_bays(lat, lon, radius=radius) or []
    # batch fetch bay statuses to reduce round-trips
    kerbside_ids = [bay.get("kerbsideid") for bay in bays if bay.get("kerbsideid")]
    status_map = get_bulk_parking_status(kerbside_ids)
    free_bays = []
    for kerbsideid, status_data in status_map.items():
        if status_data.get("status_description") == "Unoccupied":
            loc = status_data.get("location", {})
            free_bays.append(
                {
                    "kerbsideID": kerbsideid,
                    "location": loc,
                    "GoogleMapsLink": f"https://www.google.com/maps/search/?api=1&query={loc.get('lat')},{loc.get('lon')}",
                }
            )

    # build response payload
    # use timezone-aware UTC datetime
    search_time = (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )
    result = {
        "Summary": f"Search complete. {len(free_bays)} free bays found",
        "SearchRadius": radius,
        "SearchTime": search_time,
        "AvailableBayDetails": free_bays,
    }
    return jsonify(result)
