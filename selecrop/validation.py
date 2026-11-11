"""Shared public-coordinate validation."""
import math
from .errors import AssessmentError

def validate_request(payload):
    if not isinstance(payload, dict):
        raise AssessmentError("invalid_input", "Send a JSON object with latitude and longitude.")
    for key, limit in (("latitude", 90), ("longitude", 180)):
        value = payload.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not -limit <= value <= limit:
            raise AssessmentError("invalid_coordinates", f"{key.title()} must be a finite number between {-limit} and {limit}.")
    return {"latitude": payload["latitude"], "longitude": payload["longitude"]}
