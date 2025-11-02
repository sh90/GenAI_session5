import os, requests

AVIATIONSTACK_URL = "http://api.aviationstack.com/v1/flights"

def get_flight_status(flight_number: str) -> dict:
    key = os.getenv("AVIATIONSTACK_API_KEY")
    if not key:
        return {"error": "AVIATIONSTACK_API_KEY not set"}

    params = {"access_key": key, "flight_iata": flight_number}
    r = requests.get(AVIATIONSTACK_URL, params=params, timeout=20)
    if r.status_code != 200:
        return {"error": "could not retrieve flight data"}
    data = r.json()
    if not data.get("data"):
        return {"error": f"no flight info for {flight_number}"}
    f = data["data"][0]
    return {
        "flight_number": flight_number,
        "status": f.get("flight_status"),
        "departure": f.get("departure", {}).get("airport"),
        "arrival": f.get("arrival", {}).get("airport"),
    }
