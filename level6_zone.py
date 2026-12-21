
import csv,os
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
for r in loaded:
    r['driver_name'] = dict_drivers.get(r['driver_id'], 'unknown')

delivered = [r for r in loaded if r['status'] == 'delivered']

# ---level 6 : zones and times ---
# predictions:
# 1. worst should be D
# best zone shoulb be A
# 2. predicted: late night (Saturday 23), because the rush has more drivers
#    actual: Friday 17:00 (67.7%). All 5 worst slots are 5–9pm. Wrong: the rush has more drivers but even more orders
zones = {}
for d in delivered:
    zone = d['zone']
    if zone not in zones:
        zones[zone] = {'deliveries': 0, 'late': 0, 'minutes':0}
    zones[zone]['deliveries'] += 1
    if d['actual_min'] > d['promised_min']:
        zones[zone]['late'] += 1
    zones[zone]['minutes'] += d['actual_min']


zones_percentage = []
for zone, data in zones.items():
    late_pct = data['late'] * 100 / data['deliveries']
    avg_min = data['minutes'] / data['deliveries']
    deliveries = data['deliveries']
    late = data['late']

    zones_percentage.append({
        'zone': zone,
        'late_pct': round(late_pct,1),
        'avg_min': round(avg_min,1),
        'deliveries': deliveries,
        'late': late
    })
ranked = sorted(zones_percentage, key=lambda x: x['late_pct'], reverse=True)
os.makedirs('reports', exist_ok=True)
with open('reports/zone_late.csv', 'w', newline='') as file:
     writer = csv.DictWriter(file, fieldnames=['zone','deliveries','late','late_pct','avg_min'])
     writer.writeheader()
     writer.writerows(ranked)

time_slots = {}
for d in delivered:
    slot_key = (d['trade_day'].strftime('%A'), d['order_time'].hour)
    if  slot_key not in time_slots:
        time_slots[slot_key] = {'deliveries': 0, 'late': 0, 'minutes':0}
    time_slots[slot_key]['deliveries'] += 1
    if d['actual_min'] > d['promised_min']:
        time_slots[slot_key]['late'] += 1
    time_slots[slot_key]['minutes'] += d['actual_min']
        
slots = []
for slot, data in time_slots.items():
    late_pct = data['late'] * 100 / data['deliveries']
    avg_min = data['minutes'] / data['deliveries']
    deliveries = data['deliveries']
    late = data['late']
    slots.append({
        'day': slot[0],
        'hour': slot[1],
        'deliveries': deliveries,
        'late': late,
        'late_pct': round(late_pct,1),
        'avg_min': round(avg_min,1),
    })
deliveries_30 = [d for d in slots if d['deliveries'] >= 30]
ranked_slots = sorted(deliveries_30, key=lambda x: x['late_pct'], reverse=True)
#The worst slots are Friday and Sunday, 5–9pm (up to 68% late): orders outrun drivers, 
# which got worse after a full-time driver left on 31 Oct. 
# Fix: replace that driver and add peak-time driver cover on Fri/Sun evenings.
# Zone D: average 45.7 min against a 40-min promise (78% late), so the promise looks unrealistic.
#  Fix: promise 50 min for D, or a dedicated D driver at peak.
os.makedirs('reports', exist_ok=True)
with open('reports/worst_slots.csv', 'w', newline='') as file:
     writer = csv.DictWriter(file, fieldnames=['day', 'hour','deliveries','late','late_pct','avg_min'])
     writer.writeheader()
     writer.writerows(ranked_slots[:5])
