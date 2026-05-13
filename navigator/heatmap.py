import json
import plotly.graph_objects as go
from config import TRAVEL_DATES


def build_heatmap(prices_by_date: dict[str, int]) -> str:
    dates = sorted(prices_by_date.keys())
    prices = [prices_by_date[d] for d in dates]
    labels = [f"₹{p:,}" for p in prices]
    day_labels = [d[8:10] + " Jul" for d in dates]

    fig = go.Figure(go.Bar(
        x=day_labels,
        y=prices,
        text=labels,
        textposition="outside",
        marker=dict(
            color=prices,
            colorscale=[
                [0.0,  "#22c55e"],
                [0.4,  "#86efac"],
                [0.7,  "#fbbf24"],
                [1.0,  "#ef4444"],
            ],
            showscale=True,
            colorbar=dict(title="Price (₹)", tickformat=","),
        ),
        hovertemplate="<b>%{x}</b><br>Cheapest: ₹%{y:,}<extra></extra>",
    ))

    cheapest_date = min(prices_by_date, key=prices_by_date.get)
    cheapest_val = prices_by_date[cheapest_date]

    fig.update_layout(
        title=dict(text=f"Price Calendar — CCU → FRA Early July 2026<br><sup>Best day: {cheapest_date[8:10]} Jul @ ₹{cheapest_val:,}</sup>", x=0.5),
        xaxis_title="Departure Date",
        yaxis_title="Cheapest Fare (₹)",
        plot_bgcolor="#0f172a",
        paper_bgcolor="#0f172a",
        font=dict(color="#e2e8f0", family="Inter, sans-serif"),
        xaxis=dict(gridcolor="#1e293b"),
        yaxis=dict(gridcolor="#1e293b", tickformat=","),
        margin=dict(t=80, b=40, l=60, r=20),
        height=380,
    )

    return fig.to_html(full_html=False, include_plotlyjs="cdn", config={"displayModeBar": False})


def build_tracker_chart(history: list[dict]) -> str:
    if not history:
        return "<p style='color:#94a3b8'>No price history yet. Search for flights to start tracking.</p>"

    dates = [h["recorded_at"] for h in history]
    prices = [h["price_inr"] for h in history]

    fig = go.Figure(go.Scatter(
        x=dates, y=prices,
        mode="lines+markers",
        line=dict(color="#6366f1", width=2),
        marker=dict(size=6, color="#818cf8"),
        fill="tozeroy",
        fillcolor="rgba(99,102,241,0.1)",
        hovertemplate="<b>%{x}</b><br>₹%{y:,}<extra></extra>",
    ))

    fig.update_layout(
        title=dict(text="Cheapest Fare Over Time (CCU → FRA)", x=0.5),
        xaxis_title="Checked At",
        yaxis_title="Price (₹)",
        plot_bgcolor="#0f172a",
        paper_bgcolor="#0f172a",
        font=dict(color="#e2e8f0", family="Inter, sans-serif"),
        xaxis=dict(gridcolor="#1e293b"),
        yaxis=dict(gridcolor="#1e293b", tickformat=","),
        margin=dict(t=60, b=40, l=60, r=20),
        height=350,
    )
    return fig.to_html(full_html=False, include_plotlyjs="cdn", config={"displayModeBar": False})
