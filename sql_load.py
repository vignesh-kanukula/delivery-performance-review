import sqlite3
import csv,os
from datetime import timedelta
from helpers import safe_date, safe_int


conn = sqlite3.connect('deliveries.db')
conn.execute('DROP TABLE IF EXISTS deliveries')        # start fresh every run
conn.execute('''
    CREATE TABLE deliveries (
        delivery_id TEXT, trade_day TEXT, week INTEGER, weekday TEXT,
        hour INTEGER, driver TEXT, zone TEXT,
        promised_min INTEGER, actual_min INTEGER, late INTEGER
    )
''')


with open('deliveries_q4.csv') as file:
    deliveries = list(csv.DictReader(file))

errors = []
loaded = []
seen = set()
for r in deliveries:
    # # 1. skip duplicates
    if r['delivery_id'] in seen:
        errors.append({'delivery_id': r['delivery_id'], 'reason': 'duplicate'})
        continue
    seen.add(r['delivery_id'])

    # 2. skip bad order_time
    t = safe_date(r['order_time'], '%d/%m/%Y %H:%M')
    if t is None:
        errors.append({'delivery_id': r['delivery_id'], 'reason': 'bad order_time'})
        continue

    # 3. actual_min must be a whole number   → reason 'bad actual_min'
    actual = safe_int(r['actual_min'])
    if actual is None:
        errors.append({'delivery_id': r['delivery_id'], 'reason': 'bad actual_min'})
        continue

    # 4. actual_min must be 1–180            → reason 'impossible actual_min'
    if actual < 1 or actual > 180:        
        errors.append({'delivery_id':r['delivery_id'], 'reason': 'impossible actual_min'})
        continue

    # 5. trading day: 00:00–03:59 counts as the previous day
    if t.hour < 4:
        trade_day = t.date() - timedelta(days=1)
    else:
        trade_day = t.date()

    # # 6. save cleaned values and keep the row
    r['order_time'] = t                    # real datetime, not text
    r['trade_day'] = trade_day             # new column
    r['actual_min'] = actual               # int
    r['promised_min'] = int(r['promised_min'])
    r['status'] = r['status'].strip().lower()
    loaded.append(r)

with open('drivers.csv') as file:
    drivers = list(csv.DictReader(file))
dict_drivers = {}
for d in drivers:
    dict_drivers[d['driver_id']] = d['name']
for r in loaded:
    r['driver_name'] = dict_drivers.get(r['driver_id'], 'unknown')

delivered = [r for r in loaded if r['status'] == 'delivered']

rows = []
for d in delivered:
    rows.append((
        d['delivery_id'],
        str(d['trade_day']),                          # SQLite stores dates as text
        d['trade_day'].isocalendar()[1],
        d['trade_day'].strftime("%A"),                                        # weekday name
        d['order_time'].hour,                                        # hour from order_time
        d['driver_name'],                                        # driver name
        d['zone'],
        d['promised_min'],
        d['actual_min'],
        1 if d['actual_min'] > d['promised_min']  else 0,                            # late: 1 = yes, 0 = no
    ))

conn.executemany('INSERT INTO deliveries VALUES (?,?,?,?,?,?,?,?,?,?)', rows)
conn.commit()
print(conn.execute('SELECT COUNT(*), SUM(late) FROM deliveries').fetchone())
conn.close()
# 3246
# 1379