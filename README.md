# Delivery Performance Review

**Made-up data, modelled on a real pizza store's delivery reports.**

## The question
The manager's question: complaints rose in November. Is it really getting worse? Since when? Why?

## Manager memo
One-page summary of the findings and recommendations: [memo.md](memo.md)

## The data
3,701 rows, 12 weeks, 12 drivers. What was messy: duplicates, bad times, impossible values, mixed-case statuses, unknown driver IDs.

## What I did
- Level 0: explored the raw data before cleaning (Counter on status, zone and driver; blanks; odd values).
- Level 1: cleaned the data: removed 15 duplicates and logged 64 bad rows (bad times, non-numeric or impossible minutes) with reasons to errors.csv; 3,637 rows loaded. Standardised 7 status spellings into 3.
- Level 2: looked up each driver_id in drivers.csv and added the driver's name to every row (21 rows unknown)
- Level 3: 3,426 delivered, 40.3% late, mean 32.2 vs median 31 minutes. 
- Level 4: found the trends for every week and saved them to weekly_trends.csv. The late-delivery trend started increasing from week 44.
- Level 5: built a driver league table (late % and average minutes per driver, 50+ deliveries only). Mateo, who started on 12 Oct, was the slowest (74% late), and Tomasz, the fastest (26% late), left on 31 Oct. But even without Mateo, the late % rose from 32% (Sep–Oct) to 50% (Nov), so the rise is team-wide, not one driver. It started when Tomasz left and wasn't replaced.
- Level 6: compared late% for each zone and found that Zone D's average delivery time is 45 min compared to promised 40 min.
- Level 7: Created an Excel file for manager with summary, weekly, drivers with detailed numbers in it.

- Level 8 : Repeated the main trend and driver analysis in SQL using window functions, and checked every result against the Python levels.

    - **Week-over-week change (`LAG`):** each week's late % next to the previous week's. It matches Level 4 exactly, once rounding was moved to the end of the query (rounding inside the CTE made 5 weeks 0.1 points off).
    - **Running total (`SUM() OVER (ORDER BY week)`):** late deliveries so far, ending at 1,379. **721 of the 1,379 (52%) happened in the last 5 of the 12 weeks.**
    - **Driver vs team (`OVER ()`):** each driver's late % next to the team's 40.3%. The team figure is total late ÷ total deliveries, not an average of the drivers' percentages, so drivers with few deliveries don't distort it.
    - **Mateo is the only real outlier, at +34.1 points.** The next highest driver is +7.6 (Niamh).
    - Tomasz was the best driver, at −14.2 points, and he left on 31 Oct.
    - **Ranking (`RANK()`):** drivers ranked by late %, so 1 is the highest. Ranking by late count instead would be misleading: Mateo would come 6th, because he made fewer deliveries.


## Key findings
1. Late deliveries rose from about 33% to 52% from the last week of October
2. The rise is team-wide, starting after Tomasz left on 31 October.
3. Zone-D: 78% of the deliveries are late, which is affecting overall service of the shop
4. Friday and Sunday rush(5pm-9pm) needs to be readjusted, most late deliveries happen this time.

## Recommendations
1. New driver needs training!
2. Zone D: (promised time is too tight) Avg time is 45 minutes when promised time is 40 minutes. It needs new promise time.
3. Hire more drivers for Friday and Sunday (5-9pm) slots..

## What the data can't tell us
1. October 25 clocks went back by 1 hour, I don't have proper data regarding it, 
2. Usually Winter gets darker earlier there is a chance drivers slow down during night time
3. weather might also be affecting late orders.

## How to run
Requires Python 3.10+ and one extra package:

    pip install openpyxl

From the project folder, run the levels in order (each script loads and cleans the raw data itself):

    python level0_explore.py      # profile the raw data
    python level1_clean.py        # clean + reports/errors.csv
    python level2_join.py         # add driver names
    python level3_overview.py     # delivered, late %, mean vs median
    python level4_trend.py        # reports/weekly_trends.csv
    python level5_drivers.py      # reports/driver_league.csv
    python level6_zones.py        # reports/zone_late.csv, reports/worst_slots.csv
    python level7_excel.py        # reports/delivery_review.xlsx (needs the Level 4 + 5 CSVs)
    

SQL version (same results in SQLite):

    python sql_load.py            # builds deliveries.db from the cleaned data
    python sql_queries.py         # weekly, driver, zone and time-slot queries


`helpers.py` (safe_date, safe_int) must be in the same folder.

## Tools
Python (csv, collections, statistics, datetime, openpyxl), SQLite, Git

## Manager memo

One-page summary of the findings and recommendations: [memo.md](memo.md)