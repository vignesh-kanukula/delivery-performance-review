import sqlite3
conn = sqlite3.connect('deliveries.db')

def run(sql):
    for row in conn.execute(sql).fetchall():
        print(row)
    print()

# Q1 (INNER JOIN): For each contract type (full-time / part-time), show the
#     number of deliveries, the number of late deliveries, and the late %
#     (1 decimal). Join the deliveries table to the drivers table on the
#     driver's name.
# Restate: one row per contract type; deliveries + late count + late %;
#          deliveries.driver = drivers.name; GROUP BY contract.
# Prediction: part timesr will have the higher late %, because they have most deliveries
#             (think: who is in each group? Mateo and Tomasz are both full-time).
#Full-time is 36.8% late even with Mateo (74% late) in that group.
#Without Mateo, full-time would be (467 − 122) ÷ (1,268 − 164) = 31.3%.
#So part-timers are about 11 points worse than full-timers excluding Mateo, and they make 63% of all deliveries.
#Memo line: "Part-time drivers make two-thirds of deliveries and are 42% late. 
# Rush-hour cover leans on part-timers, who know the routes less well." (That last part is a hypothesis, so say "should be checked".)
# Check: full-time + part-time deliveries = 3,426, or less? 3409 total deliveries because of drivers with unkown and blanks are not joined 
run("""
SELECT contract, COUNT(*) , SUM(late) as late_count, round(AVG(late)*100,1) AS late_pct
FROM deliveries d
JOIN drivers dr ON d.driver = dr.name
GROUP BY dr.contract
""")

# Question: List the deliveries whose driver isn't in the drivers table, counted by driver name.
# Restate: deliveries with NO match in drivers; the "everyone" table (deliveries) goes after FROM;
#          LEFT JOIN drivers; keep rows where the drivers side is NULL; GROUP BY driver.
# Prediction:17 rows in total, all with the driver name unkown .
run("""
SELECT driver, COUNT(*) , SUM(late) as late_count, round(AVG(late)*100,1) AS late_pct
FROM deliveries d
LEFT JOIN drivers dr ON d.driver = dr.name
WHERE dr.driver_id IS NULL
GROUP BY d.driver
""")

# Question: For each driver, show their total deliveries and the number of different weeks they worked.(fan-out trap)
run("""
WITH del_per_driver AS(
SELECT  driver, COUNT(*) AS delivery_count
FROM deliveries
GROUP BY driver),
weeks_per_driver AS(
SELECT  driver, COUNT(DISTINCT week) AS weeks
FROM deliveries
GROUP BY driver
)
SELECT d.driver, d.delivery_count, w.weeks
FROM del_per_driver d
JOIN weeks_per_driver w ON d.driver = w.driver
ORDER BY d.driver
""")

# Q1: late % by time slot
# Restate: one row per time slot (4 rows), with deliveries and late %. CASE builds the slot from hour.
# predictions 
# 1. every day rush slots from 5pm to 9pm should be most deliveries
# 2. evening slots be worst with more deliveries
# 3. lat night should be better than rush with less orders, with less order zone d shouldnt be much worse than rush slots

run("""
SELECT 
    CASE 
        WHEN hour BETWEEN 10 AND 14 THEN 'lunch'
        WHEN hour BETWEEN 15 AND 16 THEN 'afternoon'
        WHEN hour BETWEEN 17 AND 21 THEN 'evening'
        ELSE 'late night'
    END AS slot,
    COUNT(*) AS delivery_count,SUM(late) as late_count,round(AVG(late)*100,1) AS late_pct
FROM deliveries
GROUP BY slot
""")

run("""
SELECT hour, COUNT(*) FROM deliveries GROUP BY hour ORDER BY hour
""")

#Q2: weekday vs weekend
#Restate: 2 rows, weekday and weekend, with deliveries and late %. CASE on weekday: Saturday and Sunday are the weekend.
#predictions :
# weekends are more busy , with highest number of orders and late orders
run("""
SELECT 
    CASE 
       WHEN weekday IN ('Friday','Saturday','Sunday') THEN 'Fri–Sun' ELSE 'Mon–Thu' END AS days,
    COUNT(*) AS delivery_count,SUM(late) as late_count,round(AVG(late)*100,1) AS late_pct
FROM deliveries
GROUP BY days
""")

# Then Q3, late % by month, using strftime('%m', trade_day):
#predictions: in october tomsaz leftthen late started increasing it should be november . october and september
run("""
SELECT strftime('%m', trade_day) AS month,COUNT(*) AS deliveries, round(AVG(late)*100,1) AS late_pct
FROM deliveries
GROUP BY month
""")


#Q1: "12-week average" means the average of the 12 weekly late %s. It is not the overall late % (all late deliveries ÷ all deliveries). The two give different numbers. You'll need to decide which one the question means, and say why.
# restate: ne row per week, with columns week and late_pct, keeping only the weeks where late_pct is above the average.
# avg 12 week late % is 41%
# around 5-7 will be above 12 week avg, because late pct% from week 44
run("""
SELECT week, round(AVG(late)*100,1) AS late_pct, (SELECT AVG(late)*100 FROM deliveries )AS avg_late
FROM deliveries 
GROUP BY week 
HAVING late_pct > avg_late

""")

run("""
WITH weekly AS(
SELECT week, AVG(late)*100 AS late_pct
FROM deliveries
GROUP BY week
)
SELECT week, late_pct
FROM weekly
WHERE late_pct > (SELECT AVG(late_pct) FROM weekly)
""")

