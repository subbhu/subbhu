from flask import Flask, render_template, request, jsonify
from config import ORIGIN, DESTINATION, TRAVEL_DATES, NEARBY_AIRPORTS, ORIGIN_CITY, DESTINATION_CITY
from navigator.amadeus_client import search_flights, get_cheapest_by_date, is_demo
from navigator.tracker import log_prices, get_history, get_cheapest_history, check_drop
from navigator.heatmap import build_heatmap, build_tracker_chart
from navigator.stopovers import get_stopovers
from navigator.tips import get_tips

app = Flask(__name__)


@app.route("/")
def dashboard():
    date = request.args.get("date", TRAVEL_DATES[0])
    flights = search_flights(ORIGIN, DESTINATION, date)
    log_prices(flights)

    current_min = min(f["price_inr"] for f in flights) if flights else 0
    drop_alert = check_drop(current_min)

    prices_by_date = get_cheapest_by_date(ORIGIN, DESTINATION, TRAVEL_DATES)
    heatmap_html = build_heatmap(prices_by_date)
    best_date = min(prices_by_date, key=prices_by_date.get)

    return render_template(
        "dashboard.html",
        flights=flights,
        selected_date=date,
        travel_dates=TRAVEL_DATES,
        heatmap_html=heatmap_html,
        best_date=best_date,
        best_price=prices_by_date[best_date],
        drop_alert=drop_alert,
        demo=is_demo(),
        origin=ORIGIN, destination=DESTINATION,
        origin_city=ORIGIN_CITY, destination_city=DESTINATION_CITY,
    )


@app.route("/tracker")
def tracker():
    history = get_cheapest_history()
    chart_html = build_tracker_chart(history)
    raw = get_history()
    return render_template(
        "tracker.html",
        chart_html=chart_html,
        history=raw[:50],
        demo=is_demo(),
        origin=ORIGIN, destination=DESTINATION,
        origin_city=ORIGIN_CITY, destination_city=DESTINATION_CITY,
    )


@app.route("/airports")
def airports():
    results = []
    for ap in NEARBY_AIRPORTS:
        flights = search_flights(ap["code"], DESTINATION, TRAVEL_DATES[0])
        best = min(flights, key=lambda x: x["price_inr"]) if flights else None
        results.append({
            **ap,
            "best_price": best["price_inr"] if best else None,
            "best_airline": best["airline"] if best else "N/A",
        })
    results = sorted(results, key=lambda x: (x["best_price"] or 9999999))
    return render_template(
        "airports.html",
        airports=results,
        demo=is_demo(),
        origin=ORIGIN, destination=DESTINATION,
        origin_city=ORIGIN_CITY, destination_city=DESTINATION_CITY,
    )


@app.route("/stopovers")
def stopovers():
    return render_template(
        "stopovers.html",
        stopovers=get_stopovers(),
        demo=is_demo(),
        origin=ORIGIN, destination=DESTINATION,
        origin_city=ORIGIN_CITY, destination_city=DESTINATION_CITY,
    )


@app.route("/tips")
def tips():
    all_tips = get_tips()
    critical = [t for t in all_tips if t["priority"] == "critical"]
    high = [t for t in all_tips if t["priority"] == "high"]
    other = [t for t in all_tips if t["priority"] == "medium"]
    return render_template(
        "tips.html",
        critical=critical, high=high, other=other,
        demo=is_demo(),
        origin=ORIGIN, destination=DESTINATION,
        origin_city=ORIGIN_CITY, destination_city=DESTINATION_CITY,
    )


@app.route("/api/search")
def api_search():
    date = request.args.get("date", TRAVEL_DATES[0])
    flights = search_flights(ORIGIN, DESTINATION, date)
    return jsonify(flights)


if __name__ == "__main__":
    print("\n✈  Flight Deal Navigator — CCU → FRA")
    print("   Open http://localhost:5000 in your browser\n")
    app.run(debug=True, port=5000)
