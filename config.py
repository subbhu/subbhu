ORIGIN = "CCU"
DESTINATION = "FRA"
ORIGIN_CITY = "Kolkata"
DESTINATION_CITY = "Frankfurt"
CURRENCY = "INR"

TRAVEL_DATES = [
    "2026-07-01", "2026-07-02", "2026-07-03", "2026-07-04", "2026-07-05",
    "2026-07-06", "2026-07-07", "2026-07-08", "2026-07-09", "2026-07-10",
]

PRICE_DROP_THRESHOLD = 0.10  # alert when price drops >=10%

NEARBY_AIRPORTS = [
    {"code": "CCU", "name": "Kolkata Netaji Subhash Chandra Bose", "drive_hours": 0,   "drive_cost_inr": 0},
    {"code": "BBI", "name": "Bhubaneswar Biju Patnaik",             "drive_hours": 5.5, "drive_cost_inr": 2500},
    {"code": "GAU", "name": "Guwahati Lokpriya Gopinath Bordoloi",  "drive_hours": 8,   "drive_cost_inr": 3500},
    {"code": "DEL", "name": "Delhi Indira Gandhi (fly first)",       "drive_hours": None,"drive_cost_inr": None},
]
