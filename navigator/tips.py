TIPS = [
    {
        "id": 1,
        "title": "Book Directly on the Airline's Website",
        "category": "Cancellation",
        "priority": "critical",
        "detail": (
            "Always book cancellable tickets directly at etihad.com, airindia.com, or qatarairways.com — "
            "not via MakeMyTrip, Cleartrip, or Expedia. OTAs add their own cancellation fees on top of "
            "the airline's policy, meaning you could lose ₹3,000–₹8,000 extra. The airline's own "
            "'Flex' or 'Flexi' fare lets you cancel online in minutes with refund in 7–14 days."
        ),
        "source": "Airline cancellation policies (Etihad, Air India, Qatar 2026)",
    },
    {
        "id": 2,
        "title": "Book 6–8 Weeks Before Departure",
        "category": "Timing",
        "priority": "high",
        "detail": (
            "KAYAK data shows CCU→FRA fares are ~10–15% cheaper when booked 6–8 weeks out vs. last-minute. "
            "For early July, that window is now (mid-May). Prices typically spike 2–3 weeks before departure "
            "as seats fill. Etihad often releases 'Sale' fares on Tuesday/Wednesday — check then."
        ),
        "source": "KAYAK fare analysis, Skyscanner booking window data 2026",
    },
    {
        "id": 3,
        "title": "Always Pick the Named Flexible Fare Class",
        "category": "Cancellation",
        "priority": "critical",
        "detail": (
            "Every airline has 3–4 fare tiers. The cheapest ('Saver', 'Economy Light') is non-refundable "
            "and may not even allow free seat selection. Pick the one step up: Etihad 'Flex', "
            "Air India 'Flexi', Qatar 'Comfort', Emirates 'Flex'. It costs ~10–15% more but gives "
            "free cancellation up to 24h before departure and full refund minus small admin fee."
        ),
        "source": "Etihad, Air India, Qatar, Emirates fare rules 2026",
    },
    {
        "id": 4,
        "title": "Use Incognito Mode + Clear Cookies Before Booking",
        "category": "Price",
        "priority": "medium",
        "detail": (
            "Airlines and OTAs use cookies to detect repeated searches and can show higher prices "
            "to returning visitors. Open a private/incognito window each time you search, and "
            "compare the same flight in 2–3 different browsers. Difference of ₹500–₹2,500 is common."
        ),
        "source": "FlyerTalk forums, travel hacking community reports",
    },
    {
        "id": 5,
        "title": "Set Google Flights Price Alerts (Free)",
        "category": "Tracking",
        "priority": "high",
        "detail": (
            "Go to Google Flights → search CCU→FRA → toggle 'Track prices' (bell icon). "
            "Google emails you when the price drops. It's free, works in the background, and "
            "covers most major airlines. Combine with this navigator's tracker for a double safety net."
        ),
        "source": "Google Flights Help, 2026",
    },
    {
        "id": 6,
        "title": "Check Etihad's '24-Hour Free Cancellation' Window",
        "category": "Cancellation",
        "priority": "high",
        "detail": (
            "Even non-refundable tickets (any airline flying to/from India) can be cancelled "
            "within 24 hours of booking for a full refund — as long as travel is at least 7 days away. "
            "This is mandated by DGCA rules. So you can lock in today's price and cancel within 24h "
            "if you find something better, with zero penalty."
        ),
        "source": "DGCA Civil Aviation Requirements, AkbarTravels refund guide 2026",
    },
    {
        "id": 7,
        "title": "Etihad Is Usually the Cheapest for CCU→FRA",
        "category": "Airline",
        "priority": "high",
        "detail": (
            "On the CCU→FRA route, Etihad consistently undercuts Air India by ₹10,000–₹18,000 "
            "for comparable flexible fares. The Abu Dhabi stopover is a bonus. Connection is smooth — "
            "Abu Dhabi airport is compact and T1→T3 transit takes under 20 minutes. "
            "KAYAK shows Etihad as the most-selected airline on this route in 2026."
        ),
        "source": "KAYAK route data, Expedia CCU-FRA pricing 2026",
    },
    {
        "id": 8,
        "title": "Request Wheelchair / Special Assistance in Advance",
        "category": "Comfort",
        "priority": "medium",
        "detail": (
            "If your mom would benefit from wheelchair assistance (WCHR) or any special help at the airport, "
            "request it at booking — it's free on all airlines. Etihad and Air India are especially good "
            "at this for elderly passengers. Ensures priority boarding and dedicated escort through security."
        ),
        "source": "IATA accessibility standards, Etihad special needs policy",
    },
]


def get_tips() -> list[dict]:
    return TIPS
