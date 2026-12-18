from collections import Counter
import csv, statistics
from datetime import timedelta
from helpers import safe_date, safe_int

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
#dict_drivers = {d['driver_id']: d['name'] for d in drivers}
for r in loaded:
    r['driver_name'] = dict_drivers.get(r['driver_id'], 'unknown')

#predictions
# delivered = 3426 from level 0
# late = 1500 (40%) actual 1379
# mean = around 30 actual 32.22
# meadian = 28  actual 31.0

delivered = [r for r in loaded if r['status'] == 'delivered']
print(f'Delivered: {len(delivered)}')

late = [r for r in delivered if r['actual_min'] > r['promised_min']]
late_per = len(late)/ len(delivered) * 100
print(f'Late: {len(late)} ({late_per:.1f}%)')


minutes = [r['actual_min'] for r in delivered]
mean_minutes = statistics.mean(minutes)
median_minutes = statistics.median(minutes)
print(f'Mean minutes: {mean_minutes:.1f}')
print(f'Median minutes: {median_minutes}')







