import os
import random
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

_DEMO_MODE = not (os.getenv("AMADEUS_CLIENT_ID") and os.getenv("AMADEUS_CLIENT_SECRET")
                  and os.getenv("AMADEUS_CLIENT_ID") != "your_client_id_here")

_AIRLINES = {
    "EY": {"name": "Etihad Airways",   "via": "Abu Dhabi (AUH)",    "duration": "14h 20m", "cancellable": True,  "fare_label": "Flex"},
    "AI": {"name": "Air India",         "via": "Delhi (DEL)",        "duration": "15h 45m", "cancellable": True,  "fare_label": "Flexi"},
    "QR": {"name": "Qatar Airways",     "via": "Doha (DOH)",         "duration": "14h 50m", "cancellable": True,  "fare_label": "Comfort"},
    "EK": {"name": "Emirates",          "via": "Dubai (DXB)",        "duration": "15h 10m", "cancellable": True,  "fare_label": "Flex"},
    "TK": {"name": "Turkish Airlines",  "via": "Istanbul (IST)",     "duration": "16h 30m", "cancellable": True,  "fare_label": "Comfort"},
    "6E": {"name": "IndiGo + Partner",  "via": "Various",            "duration": "18h+",    "cancellable": False, "fare_label": "Saver"},
}

_BASE_PRICES = {
    "EY": 27500, "AI": 44000, "QR": 36000, "EK": 39000, "TK": 31000, "6E": 24000,
}


def _mock_flights(date: str) -> list[dict]:
    random.seed(date)
    results = []
    for code, info in _AIRLINES.items():
        variation = random.uniform(-0.08, 0.12)
        price = int(_BASE_PRICES[code] * (1 + variation))
        results.append({
            "airline_code": code,
            "airline": info["name"],
            "via": info["via"],
            "duration": info["duration"],
            "price_inr": price,
            "cancellable": info["cancellable"],
            "fare_label": info["fare_label"],
            "date": date,
            "demo": True,
        })
    return sorted(results, key=lambda x: x["price_inr"])


def _mock_price_for_date(date: str) -> int:
    random.seed(date + "min")
    return int(random.uniform(24000, 45000))


def is_demo() -> bool:
    return _DEMO_MODE


def search_flights(origin: str, destination: str, date: str) -> list[dict]:
    if _DEMO_MODE:
        return _mock_flights(date)
    try:
        from amadeus import Client, ResponseError
        amadeus = Client(
            client_id=os.getenv("AMADEUS_CLIENT_ID"),
            client_secret=os.getenv("AMADEUS_CLIENT_SECRET"),
            hostname=os.getenv("AMADEUS_HOSTNAME", "test"),
        )
        response = amadeus.shopping.flight_offers_search.get(
            originLocationCode=origin,
            destinationLocationCode=destination,
            departureDate=date,
            adults=1,
            currencyCode="INR",
            max=10,
        )
        return _parse_amadeus(response.data)
    except Exception:
        return _mock_flights(date)


def get_cheapest_by_date(origin: str, destination: str, dates: list[str]) -> dict[str, int]:
    results = {}
    for date in dates:
        flights = search_flights(origin, destination, date)
        if flights:
            results[date] = min(f["price_inr"] for f in flights)
        else:
            results[date] = _mock_price_for_date(date)
    return results


def _parse_amadeus(data: list) -> list[dict]:
    out = []
    for offer in data:
        try:
            seg = offer["itineraries"][0]["segments"]
            via_codes = [s["arrival"]["iataCode"] for s in seg[:-1]]
            via = " → ".join(via_codes) if via_codes else "Direct"
            duration_raw = offer["itineraries"][0]["duration"]
            duration = duration_raw.replace("PT", "").replace("H", "h ").replace("M", "m").strip()
            price = int(float(offer["price"]["grandTotal"]))
            airline_code = offer["validatingAirlineCodes"][0] if offer.get("validatingAirlineCodes") else seg[0]["carrierCode"]
            airline_info = _AIRLINES.get(airline_code, {})
            out.append({
                "airline_code": airline_code,
                "airline": airline_info.get("name", airline_code),
                "via": via,
                "duration": duration,
                "price_inr": price,
                "cancellable": airline_info.get("cancellable", False),
                "fare_label": airline_info.get("fare_label", "Check site"),
                "date": offer["itineraries"][0]["segments"][0]["departure"]["at"][:10],
                "demo": False,
            })
        except (KeyError, IndexError):
            continue
    return sorted(out, key=lambda x: x["price_inr"])
