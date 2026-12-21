import time
import requests

NOMINATIM_URL = "https://openstreetmap.org"
OPENSKY_URL = "https://opensky-network.org"
HEADERS = {"User-Agent": "aeroplanes-coursework/1.0 (student-project)"}


def get_country_bbox(country: str) -> dict | None:
    params = {
        "country": country,
        "format": "json",
        "limit": 1,
    }
    response = requests.get(
        NOMINATIM_URL, params=params, headers=HEADERS, timeout=15
    )
    response.raise_for_status()
    data = response.json()
    if not data:
        return None

    south, north, west, east = map(float, data[0]["boundingbox"])
    return {
        "name": country,
        "lamin": south,
        "lomin": west,
        "lamax": north,
        "lomax": east,
    }


def get_aeroplanes_in_bbox(bbox: dict) -> list[dict]:
    params = {
        "lamin": bbox["lamin"],
        "lomin": bbox["lomin"],
        "lamax": bbox["lamax"],
        "lomax": bbox["lomax"],
    }
    response = requests.get(
        OPENSKY_URL, params=params, headers=HEADERS, timeout=20
    )
    response.raise_for_status()
    states = response.json().get("states") or []

    aeroplanes = []
    for state in states:
        callsign = (state[1] or "").strip() or None
        aeroplanes.append(
            {
                "icao24": state[0],
                "callsign": callsign,
                "origin_country": state[2],
                "longitude": state[5],
                "latitude": state[6],
                "baro_altitude": state[7],
                "velocity": state[9],
            }
        )
    return aeroplanes


def fetch_countries_and_aeroplanes(countries: list[str]) -> list[tuple[dict, list[dict]]]:
    result = []
    for country in countries:
        bbox = get_country_bbox(country)
        time.sleep(1.1)
        if bbox is None:
            continue
        aeroplanes = get_aeroplanes_in_bbox(bbox)
        result.append((bbox, aeroplanes))
    return result
