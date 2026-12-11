# Chart design spec: Crowded Sky

**Owner:** Elle (design lead) · **For:** Payton (build) and Diana (data) 

This file says what the chart should look like and why. The "why" lines also become the Design section of the paper, so each choice is tied to a course idea.

Files in this folder:

| File | What it is |
|---|---|
| `design-spec.md` | This spec |
| `reference_chart.py` | A working Altair version of this spec (needs Altair 5.4 or newer). Tested with fake data; the filters, timeline, and event highlight were all checked in a browser. Payton, use it as a starting point or ignore it. |
| `spec-mockup.png` | The layout drawn with **fake data**. Do not use it in the paper or the slides. |
| `final_chart` | Builds on reference_chart.py and outputs the final visualization. |
| `crowded-sky.html` | The complete visualization in an html file. |
---

## 1. What the chart has to do

Show every cataloged object humans have put in Earth orbit, so a curious non-expert can see how crowded it has become and where the debris came from.

| Research question | Where the chart answers it |
|---|---|
| **RQ1.** How has the number of objects grown, and how much of it is debris? | The timeline (payloads launched per year) and the color split in the orbit view; dragging on the timeline shows what each era left in orbit |
| **RQ2.** What were the biggest debris events, and how much of each is still in orbit? | The debris-event menu, which highlights one event's pieces and counts them, together with the "In orbit / Fell back to Earth" filter |

The interaction follows Shneiderman's mantra (1996): **overview first** (the full orbit view), **zoom and filter** (timeline, type, and status filters), **details on demand** (tooltip).

## 2. Layout

```
Crowded Sky: everything humans have put in orbit
Each dot is one cataloged object. Distance from Earth shows altitude (log scale); the angle has no meaning.
Hover for details. Source: CelesTrak SATCAT, <date>.
Object type (click to filter):  ● Payload  ● Debris  ● Rocket body  ● Unknown
┌──────────────────────────────────────────┐
│ <event note and count, when one is picked> │
│              . · ˙ GEO ring ˙ · .         │
│          .   . · LEO ring · .   .         │
│         .   :   ( Earth )   :   .         │   ORBIT VIEW 600 × 600
│          .   ' · . . . . · '   .          │
│              ' · . GPS ring · '           │
└──────────────────────────────────────────┘
┌──────────────────────────────────────────┐
│ TIMELINE 600 × 100: payloads launched per year │  ← drag to filter by years
└──────────────────────────────────────────┘
Show: (•) In orbit   ( ) Fell back to Earth   ( ) All
Highlight a debris event: [ None ▾ ]
```

## 3. Encodings

| Element | Choice | Why |
|---|---|---|
| Mark | One small dot per object (area 8 px², 40% opacity) | Each object is one item, and a dot is the simplest mark for it. Transparency shows density where thousands of dots overlap. |
| Distance from Earth | Average altitude = (apogee + perigee) / 2, **log scale**. Earth's edge is 100 km, and each factor of 10 in altitude moves a dot the same distance outward. | Distance from a common center is a position judgment, one of the more accurate channels (Cleveland & McGill, 1984). Altitudes span more than three orders of magnitude, so a linear scale would crush low Earth orbit, where most objects are, against Earth's edge. The subtitle says "log scale" so nobody reads distances literally. |
| Angle around Earth | **No meaning.** Dots are spread evenly around Earth by their catalog number, so each object always lands in the same place. | It works like jitter: it spreads dots out so they don't pile up on one spot. We say so in the subtitle, so readers don't look for a pattern that isn't there. |
| Earth | A light gray disc in the middle, labeled. Not to scale. | Gives the picture its anchor: everything is "around Earth," which matches how people imagine space. |
| Rings | Dashed circles at 2,000 km (top of low Earth orbit), 20,200 km (GPS), and 35,786 km (geostationary), labeled | Most readers cannot decode a log scale on their own; real orbits they've heard of give them landmarks. With real data, the geostationary ring should fill with dots by itself. |
| Color | Object type (4 values) | Hue is the right channel for categories. Debris is orange so it stands out, because debris awareness is the point of the project. |
| Timeline | Bars of payloads launched per year, on a common scale | Time no longer fits in the orbit view, so it gets its own small chart where it is read accurately as bar position and length. |

**Why an orbit view.** It looks like what it shows: stuff crowding around Earth. Lee et al. (2021) argue that representations close to the real thing help people grasp the scale behind numbers ("data visceralization"). We get some of that effect while staying flat and 2D: Borkin et al. (2011) found doctors diagnosed more accurately with 2D views than with 3D ones.

## 4. Colors

| Object type | Hex | Notes |
|---|---|---|
| Payload | `#257de0` (blue) | |
| Debris | `#f47230` (orange) | The emphasis color |
| Rocket body | `#00b894` (aqua) | |
| Unknown | `#9e9e9e` (gray) | Small group, kept neutral |
| Earth | `#ececec` (light gray) | Background shape, not data |
| Rings | `#c2c2c2` (gray, dashed) | Reference lines, not data |

- **Checked for colorblind safety.** The three hues pass a colorblind-safety checker for every pair, which a dot chart needs because any two colors can end up side by side. Worst colorblind difference ΔE 12.6 (target 8 or more); worst normal-vision difference 23.0 (floor 15).
- **Why gray for Unknown.** It is a small group that tells the reader little, so it gets a neutral gray instead of a fourth hue competing for attention.
- **Contrast.** Orange and aqua are below 3:1 contrast on white, so color must never be the only cue: keep the legend's text labels visible at all times and show the type in the tooltip.
- **Avoid:** rainbow or default 10-color palettes (Borkin et al., 2011), red for debris (it reads as an error or alert), and text drawn in the series colors.

## 5. Interaction

**Tooltip (details on demand).** Fields, in this order, with these labels:

| Label | Field |
|---|---|
| Name | `OBJECT_NAME` |
| Catalog number | `NORAD_CAT_ID` |
| International designator | `OBJECT_ID` |
| Type | Readable label (Payload, Debris, Rocket body, Unknown) |
| Owner | `OWNER` (a country or agency code; spelling these out is a nice-to-have) |
| Launched | `LAUNCH_DATE`, formatted like "May 10, 1999" |
| Fell back to Earth | `DECAY_DATE`, or "Still in orbit" |
| Average altitude (km) | Computed, comma-formatted, no decimals |
| Lowest point (km) | `PERIGEE` |
| Highest point (km) | `APOGEE` |

**Type filter.** Click a legend entry to highlight one type; the others fade to 3% opacity instead of vanishing, so the context stays. Shift-click selects more than one.

**Status filter.** Radio buttons: In orbit / Fell back to Earth / All. **Default: In orbit**, because "what is up there right now" is the awareness message, and fewer dots also loads faster.

**Timeline filter.** Drag across years in the timeline, and the orbit view shows only objects launched in those years; double-click to reset. Dragging across 2019 to today, for example, shows how much of low Earth orbit the new satellite constellations fill. The timeline counts payloads only, because debris is usually cataloged with its parent satellite's launch date, so counting debris by year would create fake spikes.

**Debris-event highlight.** A dropdown: None / Fengyun-1C (2007 test) / Iridium 33 and Cosmos 2251 (2009 collision) / Cosmos 1408 (2021 test). Picking an event turns that event's pieces solid orange, fades everything else, and shows a one-line note plus a count at the top left, such as "2,633 pieces still in orbit" (fake-data number). The count follows the status filter, so switching to "Fell back to Earth" shows how much of that event's debris has already reentered. That pair of numbers is the answer to RQ2.

## 6. Debris events

| Menu label | Note shown | Name prefix in SATCAT |
|---|---|---|
| Fengyun-1C (2007 test) | Jan 11, 2007: China destroyed its own Fengyun-1C weather satellite with a missile. | `FENGYUN 1C DEB` |
| Iridium 33 and Cosmos 2251 (2009 collision) | Feb 10, 2009: a working Iridium satellite and a dead Russian satellite collided. | `IRIDIUM 33 DEB`, `COSMOS 2251 DEB` |
| Cosmos 1408 (2021 test) | Nov 15, 2021: Russia destroyed its own Cosmos 1408 satellite with a missile. | `COSMOS 1408 DEB` |

**Diana:** please confirm these name prefixes in the real CSV (SATCAT spells Kosmos as "COSMOS"). They are also how you count each event's debris for RQ2, so the chart and the paper will report the same numbers.

## 7. Text on the page

- **Title:** Crowded Sky: everything humans have put in orbit
- **Subtitle:** Each dot is one cataloged object. Distance from Earth shows altitude (log scale); the angle has no meaning. Hover for details. Source: CelesTrak SATCAT, downloaded *(date)*.
- **Above the chart (Elle writes):** three sentences on how to read it.
- **Below the chart:** a link to the CSV as the table view, plus two honest limits: objects smaller than about 10 cm are not tracked, so they are not in the catalog or on this chart; and Earth and the distances are not to scale.

## 8. Things to avoid

No rainbow palette, no 3D, no linear altitude scale, no number labels on dots, no text in series colors, and never drop "log scale" or "the angle has no meaning" from the subtitle.

## 9. Size and speed

- About 30,000 dots in orbit by default and over 60,000 with "All". Keep `alt.data_transformers.disable_max_rows()`; Altair stops at 5,000 rows without it.
- Keep only the columns the chart uses. With the data inside the HTML, the file is about 10 MB per 33,000 objects. If the page is slow on GitHub Pages, save the data as a JSON file next to the HTML and point the chart at its URL.

## 10. Open questions

1. **Diana:** do the event name prefixes in section 6 match the real CSV?
2. **Payton:** where will the chart live, GitHub Pages or an HTML file in the repo? Can the radio buttons and dropdown move above the chart with a little CSS?
3. **Both:** if anything here is hard to build, say so by Mon Dec 7 and I'll simplify it.

## 11. Alternatives we considered

| Layout | Why we didn't pick it |
|---|---|
| Scatter plot of launch date against altitude (version 1 of this spec) | Accurate for time, but it looks like any other chart, and it doesn't show "around Earth." Its time axis now lives on as the linked timeline. |
| Orbit view with angle = launch date | Puts time back in the picture, but the post-2019 surge would be squeezed into a thin wedge, and 1957 would sit right next to 2026 at the top. |
| Stacked areas of objects in orbit per year, by type | Answers RQ1 directly, but hides individual objects, so readers can't look one up. |

## 12. Changes after user feedback

*To fill in Wed Dec 9, after the feedback round: 1 or 2 changes, each with the feedback that led to it and a before-and-after screenshot. This section becomes the user feedback paragraph in the paper.*

| Change | Feedback that led to it | Before | After |
|---|---|---|---|
| | | | |

---

**Sources for the "why" lines** (all in `paper/references.bib`): Cleveland & McGill 1984; Shneiderman 1996; Segel & Heer 2010; Borkin et al. 2011; Lee et al. 2021; Satyanarayan et al. 2017 (Vega-Lite, which Altair is built on).
