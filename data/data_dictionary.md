# Data dictionary: satcat_clean.csv

**Source:** CelesTrak Satellite Catalog (SATCAT), raw CSV from https://celestrak.org/satcat/ (T. S. Kelso).
**Snapshot:** downloaded 2026-12-05; catalog current as of 2026-12-05 19:14:50 UTC.
**Raw file:** data/satcat.csv, kept exactly as downloaded. **Clean file:** data/satcat_clean.csv.
**Made by:** notebooks/crowded_sky_data_analysis.ipynb

## Columns

| Column | Meaning |
|---|---|
| `OBJECT_NAME` | Object name from the catalog |
| `OBJECT_ID` | International designator (launch year, launch number, piece letters) |
| `NORAD_CAT_ID` | NORAD catalog number (unique ID; can now have 6 digits) |
| `OBJECT_TYPE` | Raw type code: PAY, R/B, DEB or UNK |
| `type` | Readable type: Payload, Rocket body, Debris, Unknown |
| `OWNER` | Owner country or agency code, as in the catalog |
| `launch_date` | Launch date (YYYY-MM-DD). Debris carries the launch date of the object it broke off from |
| `launch_year` | Year of launch_date |
| `decay_date` | Date the object fell back to Earth; empty if still in orbit |
| `decay_year` | Year of decay_date |
| `status` | In orbit (no decay date) or Fell back to Earth |
| `perigee_km` | Lowest point of the orbit above Earth, km |
| `apogee_km` | Highest point of the orbit above Earth, km |
| `alt_km` | Average altitude = (apogee + perigee) / 2, km |
| `launch_id` | Launch number (first 8 characters of OBJECT_ID); debris shares it with its parent |
| `debris_source` | For debris: the object it came from (name without DEB); empty for other types |
| `event` | One of the three debris events in the design spec, or None |
| `DATA_STATUS_CODE` | Catalog data status code (blank, or a code such as NCE for no current orbit data) |
| `ORBIT_TYPE` | Catalog orbit type code |

## Cleaning log

| Step | Rows |
|---|---|
| Raw file | 71,523 |
| Earth orbit only (ORBIT_CENTER = EA) | 71,093 |
| With a launch date | 71,093 |
| Final clean rows | 71,093 |
|   of which still in orbit | 35,322 |
|   of which with an altitude of 100 km or more (drawn in the orbit view) | 69,427 |

## Limits

* Objects smaller than about 10 cm are not tracked, so they are not in the catalog.
* Debris is listed with the launch date of its parent object, not the date it broke off.
* The catalog changes every day; all numbers refer to this snapshot.