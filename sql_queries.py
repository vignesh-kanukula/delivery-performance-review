import sqlite3
conn = sqlite3.connect('deliveries.db')

def run(sql):
    for row in conn.execute(sql).fetchall():
        print(row)
    print()

# for each week, how many deliveries, how many late, and the late %, in week order.
# Restate: late pct from avg(late) by week, group by week and count(*) for number of deliveries
# no need fro where and having
# prediction for week 47 294,178,60 
run("""
SELECT week, COUNT(*) AS deliveries, SUM(late) AS late, round(AVG(late)*100,1) AS late_pct
FROM deliveries
GROUP BY week
ORDER BY week 
""")

# each driver's deliveries, late count, late % and average minutes, only for drivers with 50 or more deliveries, worst late % first.
#RESTATE: late pct for drivers with more than 50 deliveries, group by driver, use having to filter 
# best driver tomasz, worst mateo
run("""
SELECT driver, COUNT(*) AS deliveries, SUM(late)AS late_count, ROUND(AVG(late)*100,1) AS late_pct, ROUND(AVG(actual_min),1) AS avg_min
FROM deliveries
GROUP BY driver
HAVING COUNT(*) >= 50
ORDER BY late_pct DESC

""")

#each zone's deliveries, late count, late % and average minutes, worst first.
run("""
SELECT zone, COUNT(*) AS deliveries, SUM(late) AS late, ROUND(AVG(late)*100,1) AS late_pct, ROUND(AVG(actual_min),1) AS avg_min
FROM deliveries
GROUP BY zone
ORDER BY late_pct DESC

""")

#the 5 (weekday, hour) slots with the highest late %, only counting slots with 30 or more deliveries.
run("""
SELECT weekday, hour, COUNT(*) AS deliveries, ROUND(AVG(late)*100,1) AS late_pct
FROM deliveries
GROUP BY weekday, hour 
HAVING COUNT(*) >= 30
ORDER BY late_pct DESC
LIMIT 5
""")

#Restate: one row per week; late %; last week's late %; the change.
# 37 32 None None
# 38 35 32 3
# 39 30 35 -5
run("""
WITH weekly AS (
    SELECT week,  AVG(late)*100 AS late_pct      -- your Q1 from Monday
    FROM deliveries
    GROUP BY week
)
SELECT week,
       ROUND(late_pct,1),
       LAG(late_pct) OVER (ORDER BY week) AS prev_pct,
       ROUND(late_pct - LAG(late_pct) OVER (ORDER BY week), 1) AS change
       FROM weekly
ORDER BY week

""")

#Restate: one row per week, with that week's late count and the late count so far
#week 37 - 91
# week 38 - 91+ 101
# week 39 - 91+101+87
run("""
WITH weekly AS (
    SELECT week, SUM(late) AS late_count      
    FROM deliveries
    GROUP BY week
)
SELECT week,
       late_count,
       SUM(late_count) OVER (ORDER BY week) AS running_late
FROM weekly
ORDER BY week
""")

# Part 3: each driver's late % next to the team average
#Restate: one row per driver (50+ deliveries), with the driver's late %, 
# the team late %, and the difference.
run("""
WITH drivers AS (
    SELECT driver,COUNT(*) AS deliveries, SUM(late) AS late_count, ROUND(AVG(late)*100.0,1)AS driver_pct 
    FROM deliveries
    GROUP BY driver
    HAVING COUNT(*) >= 50
)
SELECT driver,
       late_count,
       driver_pct,
       ROUND(SUM(late_count) OVER () * 100.0 / SUM(deliveries) OVER (), 1) AS team_pct,
       ROUND(driver_pct - (SUM(late_count) OVER () * 100.0 / SUM(deliveries) OVER ()), 1) AS vs_team,
       RANK() OVER (ORDER BY late_count DESC) AS late_rank

FROM drivers
ORDER BY vs_team DESC
""")

