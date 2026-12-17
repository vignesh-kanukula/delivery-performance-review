from collections import Counter
import csv
from helpers import safe_date,safe_int
from datetime import timedelta
# there are around 10-15 duplicate delivery ids are there
# around 5-10 beacuse 3 null values and some formats
# bad actual as of now 35 
# 
# 15 + 5 + 35 + 3686 = 3107 rough figures 
with open('deliveries_q4.csv') as file:
    deliveries = list(csv.DictReader(file))

errors = []
loaded = []
seen = set()
for r in deliveries:
    # 1. duplicate check   (you have this)
    if r['delivery_id'] in seen:
        errors.append({'delivery_id': r['delivery_id'], 'reason': 'duplicate'})
        continue
    seen.add(r['delivery_id'])

    # 2. order_time check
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

    if t.hour < 4:
        trade_day = t.date() - timedelta(days=1)
    else:
        trade_day = t.date()

    # 5. passed everything → append to loaded
     # 6. put the cleaned values back into the row, then keep it
    r['order_time'] = t                    # real datetime, not text
    r['trade_day'] = trade_day             # new column
    r['actual_min'] = actual               # int
    r['promised_min'] = int(r['promised_min'])
    r['status'] = r['status'].strip().lower()
    loaded.append(r)

print('Errors:', Counter(e['reason'] for e in errors))
print('Loaded:', len(loaded))
print('Check:', len(errors) + len(loaded))     # must be 3701

import os
os.makedirs('reports', exist_ok=True)
with open('reports/errors.csv', 'w', newline='') as file:
    writer = csv.DictWriter(file, fieldnames=['delivery_id', 'reason'])
    writer.writeheader()
    writer.writerows(errors)

c = Counter(e['reason'] for e in errors)

print('Rows read:', len(deliveries))
print('Duplicates removed:', c['duplicate'])
print(f"Errors: {c['bad order_time']} bad order_time, {c['bad actual_min']} bad actual_min, {c['impossible actual_min']} impossible actual_min")
print('Rows loaded:', len(loaded))