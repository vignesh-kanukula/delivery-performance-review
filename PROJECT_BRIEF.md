# Project: Delivery Performance Review (Sep–Nov 2026)

**Made-up data, modelled on a real pizza store. Untimed. Built to learn, not to race.**

## The real-life situation
Your area manager emails you:
> "Customer complaints about late deliveries went up in November. Before Christmas, I need to know:
> is it really getting worse, since when, and why? Is it certain drivers, certain areas, or certain times?
> Send me a short summary and the numbers behind it."

You have 12 weeks of delivery data exported from the store system. The export is **messy**, like real exports are.

## Your files
- `deliveries_q4.csv`: 3,701 rows (7 Sep – 29 Nov 2026)
  - `delivery_id, order_time, driver_id, zone, promised_min, actual_min, status`
- `drivers.csv`: 12 drivers
  - `driver_id, name, contract, start_date`

## Rules (decide nothing else without asking)
- **Late** = `actual_min > promised_min`.
- Only **delivered** orders count for performance (clean the status first).
- **Trading day:** the store closes after midnight. An order at **00:00–03:59 belongs to the PREVIOUS day.**
  (An order at 01:30 on Saturday counts for Friday.)
- **Duplicate rows:** the export sometimes repeats a row. Keep the first copy of each `delivery_id` only.
- `actual_min` must be a whole number from **1 to 180**. Anything else is an error.
- A blank or unknown `driver_id` → keep the row, driver name = `'unknown'`.
- Every row you drop goes into `reports/errors.csv` with **delivery_id and reason**.

## How we work
- **Every level:** predictions WITH reasons → code → paste output → I check → commit.
- 20-minute rule: struggle first, then ask for hint 1.
- One file per level is fine at first. You'll tidy it into functions at the end.
- **New GitHub repo:** `delivery-performance-review`. This is portfolio work, so commit after each level.

---

## Level 0: Look before you code (new: exploring big data)
You can't eyeball 3,701 rows. So:
1. Print the first 5 rows and the total number of rows.
2. Use `collections.Counter` to count the values in `status`, `zone` and `driver_id`.
3. Find the messy patterns yourself: how is `status` written? Which `driver_id`s look wrong?
4. Write a comment block called `DATA NOTES`: everything odd you found.

**Real-life skill:** "profiling" the data before trusting it. Every analyst job does this first.

## Level 1: Clean it (new: dates WITH times, duplicates, ranges, error log)
- Parse `order_time` with `'%d/%m/%Y %H:%M'`.
- Remove duplicates using a `set` of IDs you've already seen.
- Check `actual_min` is a number from 1 to 180.
- Work out the **trading day** using `timedelta(days=1)`.
- Save `reports/errors.csv` (delivery_id, reason).
- Print a **data quality summary:**
  ```
  Rows read: 3701
  Duplicates removed:15
  Errors: 10 bad order_time,33 bad actual_min, 6 impossible actual_min
  Rows loaded: 3637
  ```

## Level 2: Join the drivers (new: lookup dict from a second file)
- Read `drivers.csv` into a dict: `driver_id → name`.
- Add the driver name to every delivery. Unknown or blank IDs → `'unknown'`.
- Print: how many loaded rows have an unknown driver, and which IDs caused it.

## Level 3: The big picture (new: `statistics` module, mean vs median)
- Delivered count, late count, late %.
- **Mean** AND **median** `actual_min` (`import statistics`).
- In one line: why can the mean and the median be different?

## Level 4: Is it getting worse? (new: week numbers, change in percentage POINTS)
- Late % for each of the 12 weeks (ISO week of the **trading day**: `.isocalendar()[1]`).
- Week-over-week change in **percentage points** (35% → 41% = **+6 points**, not +17%).
- Which week had the biggest jump?
- Save `reports/weekly_trend.csv`.

## Level 5: Is it certain drivers? (new: dict of dicts, sorting by a calculated value, minimum sample size)
- For each driver: deliveries, late, late %, average minutes.
- Sort worst to best by late %.
- Only rank drivers with **50+ deliveries** (why does that matter?).
- Save `reports/driver_league.csv`.
- **Now look at `start_date` in drivers.csv.** Does it explain anything in Level 4?

## Level 6: Is it certain areas or times? (new: tuple keys, top-N with a minimum)
- Late % by zone (A, B, C, D).
- Late % by **(trading weekday, hour)**. Show the worst 5 slots with **30+ deliveries**.

## Level 7 (stretch): Excel for the manager (new: openpyxl)
- One `.xlsx` with 3 sheets: `Summary`, `Weekly`, `Drivers`. Bold headers, sensible column widths.

## Level 8: Write to the area manager
5 bullets, each in **number → cause → fix** shape.
Plus one line on **what the data can't tell you** (be honest about the limits).

---

**When it's done, you'll have a project that answers a real business question on 3,700 messy rows,
with data-quality checks, trends, a second file joined in, and a written recommendation.**
That's the kind of thing analyst and implementation interviewers ask about.
[33m679e19a[m[33m ([m[1;36mHEAD[m[33m -> [m[1;32mmain[m[33m, [m[1;31morigin/main[m[33m, [m[1;31morigin/HEAD[m[33m)[m SQL: load clean deliveries into SQLite; queries match Python; add .gitignore
[33mcf6cf10[m Level 6: zone D 78% late; worst slots Fri/Sun 5-9pm
[33me9246b6[m Level 5: Nov rise is team-wide (32%→50% excl. Mateo) after Tomasz left 31 Oct
[33mbb9b610[m Level 5: driver league (Mateo 74.4% late, Tomasz 26.1%)
[33mb3bd7ce[m Level 4: weekly trend, late % rises from ~33% to ~52% from week 44
