import requests

EXCHANGE_API_URL = "https://open.er-api.com/v6/latest/"

def get_fx(base: str, target: str) -> dict:
    r = requests.get(EXCHANGE_API_URL + base.upper(), timeout=15)
    if r.status_code != 200:
        return {"error": "could not retrieve exchange rates"}
    data = r.json()
    if data.get("result") != "success":
        return {"error": "exchange service returned failure"}
    rate = data["rates"].get(target.upper())
    if not rate:
        return {"error": f"target {target} not found"}
    return {
        "base": base.upper(),
        "target": target.upper(),
        "rate": rate,
        "formatted": f"1 {base.upper()} = {rate} {target.upper()}",
    }
