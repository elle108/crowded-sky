"""
Crowded Sky: reference version of the orbit view (see chart/design-spec.md).

This is a starting point for Payton, not the final build. It follows the
design spec: Earth in the middle, every object as a dot whose distance from
Earth shows its altitude, rings for well-known orbits, a linked timeline,
filters, and a debris-event highlight. It was tested with fake data shaped
like the SATCAT CSV, so check every "CHECK" comment against the real file.

Run (needs Altair 5.4 or newer):
    pip install "altair>=5.4" pandas
    python chart/reference_chart.py data/satcat.csv chart/crowded-sky.html
"""
import sys

import altair as alt
import numpy as np
import pandas as pd

alt.data_transformers.disable_max_rows()  # Altair stops at 5,000 rows by default

SRC = sys.argv[1] if len(sys.argv) > 1 else "data/satcat_clean.csv"
OUT = sys.argv[2] if len(sys.argv) > 2 else "chart/crowded-sky.html"
SNAPSHOT = "2026-12-05"

# ---------------------------------------------------------------- data prep
#TYPE_LABELS = {"PAY": "Payload", "DEB": "Debris", "R/B": "Rocket body", "UNK": "Unknown"}  # CHECK codes
TYPE_ORDER = ["Payload", "Debris", "Rocket body", "Unknown"]
TYPE_COLORS = ["#257de0", "#f47230", "#00b894", "#9e9e9e"]  # validated, see spec

# Debris events, matched by the start of OBJECT_NAME. CHECK the prefixes in the real CSV.
EVENTS = [
    ("Fengyun-1C (2007 test)", ("FENGYUN 1C DEB",),
     "Jan 11, 2007: China destroyed its own Fengyun-1C weather satellite with a missile."),
    ("Iridium 33 and Cosmos 2251 (2009 collision)", ("IRIDIUM 33 DEB", "COSMOS 2251 DEB"),
     "Feb 10, 2009: a working Iridium satellite and a dead Russian satellite collided."),
    ("Cosmos 1408 (2021 test)", ("COSMOS 1408 DEB",),
     "Nov 15, 2021: Russia destroyed its own Cosmos 1408 satellite with a missile."),
]
NO_EVENT = "None"
df = pd.read_csv(SRC)
df["decay_text"] = df["decay_date"].fillna("Still in orbit")

# ---------------------------------------------------------------- polar layout
# Distance from the center: Earth's edge is 1, and each factor of 10 in altitude
# adds K. So 100 km sits on Earth's edge, 2,000 km at about 2.1, GEO at about 3.2.
K, H0, LIMIT = 0.85, 100, 4.3

def radius(alt_km):
    return 1 + K * np.log10(np.asarray(alt_km, dtype=float) / H0)


# Angle carries no data. It spreads dots evenly around Earth and stays the same
# for each object every time the chart is built (golden-ratio spacing on the catalog number).
ids = pd.to_numeric(df["NORAD_CAT_ID"], errors="coerce").fillna(pd.Series(range(len(df)), index=df.index))
theta = 2 * np.pi * ((ids.to_numpy() * 0.6180339887) % 1)
r = radius(df["alt_km"])
df["px"] = r * np.cos(theta)
df["py"] = r * np.sin(theta)

keep = ["OBJECT_NAME", "OBJECT_ID", "NORAD_CAT_ID", "type", "OWNER", "launch_date", "launch_year",
        "decay_text", "status", "event", "alt_km", "perigee_km", "apogee_km", "px", "py"]
df = df[keep]

# ---------------------------------------------------------------- controls
status_pick = alt.param(
    name="status_pick", value="In orbit",
    bind=alt.binding_radio(options=["In orbit", "Fell back to Earth", "All"], name="Show: "))
event_pick = alt.param(
    name="event_pick", value=NO_EVENT,
    bind=alt.binding_select(options=[NO_EVENT] + [e[0] for e in EVENTS], name="Highlight a debris event: "))
type_pick = alt.selection_point(fields=["type"], bind="legend")  # click a legend entry
brush = alt.selection_interval(name="brush", encodings=["x"])  # drag on the timeline
selected_years = (alt.Chart(df).transform_filter(brush).transform_aggregate(first_year="min(launch_year)", last_year="max(launch_year)")
    .transform_calculate(label="'Showing objects launched between ' + " "format(datum.first_year, 'd') + ' and ' + ""format(datum.last_year, 'd')")
    .mark_text(align="left", baseline="top", fontSize=12, color="#666666")
    .encode(text="label:N", x=alt.value(15), y=alt.value(15)))

STATUS_FILTER = "status_pick == 'All' || datum.status == status_pick"
EVENT_ON = f"event_pick != '{NO_EVENT}'"

# ---------------------------------------------------------------- orbit view
SIZE = 600
dom = alt.Scale(domain=[-LIMIT, LIMIT], nice=False, zero=False)
X = alt.X("px:Q", scale=dom, axis=None)
Y = alt.Y("py:Q", scale=dom, axis=None)

points = (
    alt.Chart(df)
    .transform_filter(STATUS_FILTER)
    .transform_filter(brush)  # only objects launched in the years picked on the timeline
    .mark_circle(size=8, clip=True) #size = 8
    .encode(
        x=X, y=Y,
        color=alt.Color("type:N", title="Object type (click to filter)",
                        scale=alt.Scale(domain=TYPE_ORDER, range=TYPE_COLORS),
                        legend=alt.Legend(orient="top", symbolSize=120, symbolOpacity=1)),
        opacity=alt.when(f"{EVENT_ON} && datum.event == event_pick").then(alt.value(0.9))
                   .when(EVENT_ON).then(alt.value(0.03))
                   .when(type_pick).then(alt.value(0.4))
                   .otherwise(alt.value(0.03)),
        tooltip=[
            alt.Tooltip("OBJECT_NAME:N", title="Name"),
            alt.Tooltip("NORAD_CAT_ID:N", title="Catalog number"),
            alt.Tooltip("OBJECT_ID:N", title="International designator"),
            alt.Tooltip("type:N", title="Type"),
            alt.Tooltip("OWNER:N", title="Owner"),
            alt.Tooltip("launch_date:T", title="Launched", format="%b %d, %Y"),
            alt.Tooltip("decay_text:N", title="Fell back to Earth"),
            alt.Tooltip("alt_km:Q", title="Average altitude (km)", format=",.0f"),
            alt.Tooltip("perigee_km:Q", title="Lowest point (km)", format=",.0f"),
            alt.Tooltip("apogee_km:Q", title="Highest point (km)", format=",.0f"),
        ],
    )
    .add_params(status_pick, event_pick, type_pick)
)

# Earth, drawn as a light disc (not to scale; see the spec)
earth_px = SIZE / (2 * LIMIT)  # radius 1 in data units, in pixels
earth = alt.Chart(pd.DataFrame({"px": [0], "py": [0], "label": ["Earth"]}))
earth_disc = earth.mark_circle(size=float(np.pi * earth_px ** 2), color="#a7afb6", opacity=1).encode(x=X, y=Y)
earth_text = earth.mark_text(color="#191919", fontSize=12).encode(x=X, y=Y, text="label:N")

# Reference rings for well-known orbits
rings = pd.DataFrame({"alt_km": [2000, 20200, 35786],
                      "label": ["Low Earth orbit: below 2,000 km", "GPS: 20,200 km", "Geostationary: 35,786 km"]})
ring_pts = pd.concat([
    pd.DataFrame({"ring": row.label, "i": np.arange(181),
                  "px": radius(row.alt_km) * np.cos(np.linspace(0, 2 * np.pi, 181)),
                  "py": radius(row.alt_km) * np.sin(np.linspace(0, 2 * np.pi, 181))})
    for row in rings.itertuples()])
ring_lines = alt.Chart(ring_pts).mark_line(color="#c2c2c2", strokeDash=[4, 4], strokeWidth=1).encode(
    x=X, y=Y, detail="ring:N", order="i:Q")
# Labels alternate top and bottom so the GPS and GEO labels don't crowd each other
rings["px"] = 0.0
rings["py"] = radius(rings["alt_km"]) * np.array([1, -1, 1])
rings["dy"] = [-7, 7, -7]
ring_text = alt.layer(*[
    alt.Chart(rings).mark_text(fontSize=11, **style).encode(x=X, y=Y, text="label:N", yOffset="dy:Q")
    for style in ({"stroke": "white", "strokeWidth": 4, "strokeJoin": "round"}, {"color": "#666666"})])

# Debris-event readout, top left: what the event was and how many pieces match the filters
notes = pd.DataFrame({"event": [e[0] for e in EVENTS], "note": [e[2] for e in EVENTS],
                      "px": -LIMIT + 0.1, "py": LIMIT - 0.15})
event_note = alt.Chart(notes).transform_filter("datum.event == event_pick").mark_text(
    align="left", baseline="top", fontSize=12, color="#191919", limit=SIZE - 20).encode(x=X, y=Y, text="note:N")
event_count = (
    alt.Chart(df)
    .transform_filter(STATUS_FILTER)
    .transform_filter(f"{EVENT_ON} && datum.event == event_pick")
    .transform_aggregate(n="count()")
    .transform_calculate(
        px=f"{-LIMIT + 0.1}", py=f"{LIMIT - 0.5}",
        label="format(datum.n, ',') + (status_pick == 'In orbit' ? ' pieces still in orbit'"
              " : status_pick == 'Fell back to Earth' ? ' pieces have fallen back to Earth'"
              " : ' pieces cataloged in total')")
    .mark_text(align="left", baseline="top", fontSize=14, fontWeight="bold", color="#191919")
    .encode(x=X, y=Y, text="label:N")
)

orbit_view = alt.layer(earth_disc, ring_lines, points, earth_text, ring_text, event_note, event_count, selected_years).properties(
    width=SIZE, height=SIZE)

# ---------------------------------------------------------------- timeline
timeline = (
    alt.Chart(df)
    .transform_filter(alt.datum.type == "Payload")
    .mark_bar(color="#257de0")
    .encode(
        x=alt.X("year(launch_date):T", title="Drag across years to show only objects launched then; double-click to reset", axis=alt.Axis(format="%Y", tickCount=10, labelAngle=0)),
        y=alt.Y("count():Q", title="Payloads launched"),
        tooltip=[alt.Tooltip("year(launch_date):T", title="Year", format="%Y"), 
                 alt.Tooltip("count():Q", title="Payloads launched", format=",")]
    )
    .add_params(brush)
    .properties(width=SIZE, height=120)
)

# ---------------------------------------------------------------- assemble
chart = (
    alt.vconcat(orbit_view, timeline, spacing=16)
    .properties(title=alt.Title(
        "Crowded Sky: everything humans have put in orbit",
        subtitle=["Each dot is one cataloged object. Distance from Earth shows altitude (log scale); "
                  "the angle has no meaning.",
                  f"Hover for details. Source: CelesTrak SATCAT, {SNAPSHOT}."],
        anchor="start"))
    .configure(font="system-ui, -apple-system, Segoe UI, sans-serif")
    .configure_view(stroke=None)
    .configure_axis(gridColor="#e7e7e7", domainColor="#c2c2c2", tickColor="#c2c2c2",
                    labelColor="#666666", titleColor="#666666", titleFontWeight="normal")
    .configure_legend(labelColor="#191919", titleColor="#666666", titleFontWeight="normal")
    .configure_title(fontSize=18, subtitleColor="#666666", subtitleFontSize=12)
)

chart.save(OUT)
print(f"Saved {OUT} with {len(df):,} objects")
