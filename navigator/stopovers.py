STOPOVER_PROGRAMS = [
    {
        "airline": "Etihad Airways",
        "hub": "Abu Dhabi (AUH)",
        "program": "Abu Dhabi Stopover",
        "duration": "Up to 96 hours free",
        "perks": "Free or discounted hotel (1–2 nights), airport transfers, city tour",
        "how": "Select 'Abu Dhabi Stopover' at booking on etihad.com. Works on CCU→AUH→FRA itinerary.",
        "best_for": "Rest + explore UAE capital. Direct metro to Louvre Abu Dhabi.",
        "price_impact": "Little to none — same base fare",
        "url": "https://www.etihad.com/en-in/destinations/abu-dhabi/stopovers",
        "flag": "🇦🇪",
    },
    {
        "airline": "Qatar Airways",
        "hub": "Doha (DOH)",
        "program": "Qatar Stopover",
        "duration": "Up to 4 nights",
        "perks": "Heavily discounted hotel (from $15/night), free city tour",
        "how": "Add at checkout on qatarairways.com when booking CCU→DOH→FRA.",
        "best_for": "Budget stopover — cheapest hotel of the three programs. Souq Waqif, Museum of Islamic Art.",
        "price_impact": "None — hotel cost separate but very cheap",
        "url": "https://www.qatarairways.com/en/destinations/qatar-stopover.html",
        "flag": "🇶🇦",
    },
    {
        "airline": "Emirates",
        "hub": "Dubai (DXB)",
        "program": "Dubai Stopover",
        "duration": "Up to 4 nights",
        "perks": "Discounted hotels, My Emirates Pass (discounts at 500+ attractions/restaurants)",
        "how": "Add stopover at checkout on emirates.com for CCU→DXB→FRA.",
        "best_for": "Shopping + sightseeing. Burj Khalifa, Dubai Mall, desert safari.",
        "price_impact": "None on airfare; hotel extra",
        "url": "https://www.emirates.com/in/english/destinations/stopover/",
        "flag": "🇦🇪",
    },
    {
        "airline": "Turkish Airlines",
        "hub": "Istanbul (IST)",
        "program": "Touristanbul",
        "duration": "20–99 hours layover",
        "perks": "FREE guided Istanbul city tour + hotel (selected flights)",
        "how": "Automatically offered if layover is 20–99h on connecting ticket. Check on turkishairlines.com.",
        "best_for": "Hagia Sophia, Grand Bazaar, Bosphorus cruise — entirely free.",
        "price_impact": "None — completely complimentary",
        "url": "https://www.turkishairlines.com/en-in/flights/touristanbul/",
        "flag": "🇹🇷",
    },
]


def get_stopovers() -> list[dict]:
    return STOPOVER_PROGRAMS
