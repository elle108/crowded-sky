# Crowded Sky: data and analysis

This part of the Crowded Sky project (CIS 671) covers the data. It explains where the data comes from, how we cleaned it, and how we answered our two research questions. The interactive chart is in the `chart` folder.

**Data and analysis lead:** Diana Opiyo
**Team:** Elle Miller (design and writing), Payton Wilder (build)

## Research questions

Our first research question asks how the number of objects in Earth orbit has grown since 1957, and what share of it is debris. Our second research question asks which events produced the most debris, and how much of that debris is still in orbit today.

## Data source

We use the **CelesTrak Satellite Catalog (SATCAT)**, run by T. S. Kelso. It lists every object the United States Space Force has cataloged in space since 1957. Each row is one object.

* Website: https://celestrak.org/satcat/
* File: the raw CSV, from the line "Raw SATCAT Data (CSV, Legacy Text)" on that page
* Column meanings: https://celestrak.org/satcat/satcat-format.php
* **Snapshot used:** catalog current as of **December 5, 2026, 19:14:50 UTC**

We use the CSV and not the Legacy Text file, because the Legacy Text format cannot hold the new 6 digit catalog numbers. We froze one snapshot so that the chart, the figures and the paper all use the same data. Please follow the CelesTrak usage policy on their website when you download data.

## Files

| File | What it is |
|---|---|
| `data/satcat.csv` | Raw snapshot, exactly as downloaded. Do not edit it. The chart script reads this file. |
| `data/satcat_clean.csv` | Clean file, one row per object in Earth orbit |
| `data/data_dictionary.md` | What each column in the clean file means, plus the cleaning log |
| `data/rq1_objects_in_orbit_by_year.csv` | Objects in orbit at the end of each year, by type |
| `data/rq2_debris_sources.csv` | Every debris source, ranked by number of pieces |
| `data/rq2_three_events.csv` | The three debris events shown in the chart |
| `data/rq2_event_pieces_in_orbit_by_year.csv` | Data for Figure 3 |
| `notebooks/crowded_sky_data_analysis.ipynb` | The notebook that does all the cleaning and analysis |
| `paper/figures/fig1_objects_in_orbit_by_year.png` | Figure 1: objects in orbit per year, by type, and the debris share |
| `paper/figures/fig2_top_debris_sources.png` | Figure 2: the ten largest debris sources |
| `paper/figures/fig3_event_debris_over_time.png` | Figure 3: how fast each event's debris left orbit |

## How to run the notebook

1. Download `satcat.csv` from CelesTrak (see above). Do not open it in Excel and save it, because Excel can change the dates and the catalog numbers.
2. Put it at `data/satcat.csv`. In Google Colab, you can keep it in Google Drive and mount Drive in the notebook.
3. In the first code cell, set `SNAPSHOT_DATE` and `SNAPSHOT_TIME_UTC` to the "Current as of" date on the CelesTrak page.
4. Install the libraries if needed:
   `pip install "altair>=5.4" pandas numpy vl-convert-python`
   (`vl-convert-python` is needed to save the figures as PNG files.)
5. Run all cells from top to bottom.

## How we cleaned the data

1. **Earth orbit only.** We kept rows where `ORBIT_CENTER` is `EA`. This removed 430 objects sent to the Moon, the Sun, other planets, or docked to other objects.
2. **Readable types.** `PAY`, `R/B`, `DEB` and `UNK` became Payload, Rocket body, Debris and Unknown.
3. **Status.** An object with a decay date has fallen back to Earth. An object with no decay date is still in orbit.
4. **Average altitude** = (apogee + perigee) / 2, in km. The chart only draws objects at 100 km or higher.
5. **Debris source.** Each piece of debris is linked to the object it came from, using its name and launch number.
6. **Debris events.** The three events in the chart are found by the start of the object name (for example `FENGYUN 1C DEB`).
7. **Debris dates.** The catalog lists debris with the launch date of its parent, not the date it broke off. We estimated when each piece entered the catalog from its catalog number, which is given out in order.

| Step | Rows |
|---|---|
| Raw file | 71,523 |
| Earth orbit only | 71,093 |
| Still in orbit | 35,322 |

## Checks

* **Counts match CelesTrak.** Our count of objects in orbit is within 15 objects of the totals on the CelesTrak website for the same day (35,322 against 35,337). Debris, rocket bodies and unknown objects match exactly.
* **Event names are correct.** Finding each event's debris by name gives almost the same count as finding it by launch number. The only 5 pieces left out are debris from the rockets that launched those satellites years earlier, not from the events themselves.
* **Debris dates.** After the date fix, the debris from each event enters the catalog in the year of the event (2007, 2009 and 2021), not in the parent's launch year.

## Main results

* On December 5, 2026, there were **35,322** cataloged objects in Earth orbit: 20,470 payloads, 2,309 rocket bodies and 12,535 pieces of debris.
* Since the end of 2019, the total has grown by **77%**, and the number of payloads in orbit has grown **3.8 times**. 69% of all payloads ever launched were launched in 2020 or later.
* Debris makes up **35.5%** of everything in orbit today, down from 62% in 2019. The amount of debris has not fallen much; new satellites have grown much faster.
* China's 2007 Fengyun-1C test is the **largest single source** of debris. Of its 3,532 pieces, 2,310 (65%) are still in orbit.
* Of the 2,370 pieces from the 2009 Iridium 33 and Cosmos 2251 collision, 719 (30%) are still in orbit.
* Of the 1,806 pieces from Russia's 2021 Cosmos 1408 test, only 3 are still in orbit, because that debris was much lower (around 420 km) and fell back quickly.

## Limits

* Objects smaller than about 10 cm are not tracked, so they are not in the catalog or in our numbers.
* The dates when debris entered the catalog are estimates.
* The catalog changes every day. All numbers refer to the snapshot of December 5, 2026.
