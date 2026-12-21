from collections import Counter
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
#dict_drivers = {d['driver_id']: d['name'] for d in drivers}
for r in loaded:
    r['driver_name'] = dict_drivers.get(r['driver_id'], 'unknown')

delivered = [r for r in loaded if r['status'] == 'delivered']

late = [r for r in delivered if r['actual_min'] > r['promised_min']]

week_count = {}
for r in delivered:
    r['week'] = r['trade_day'].isocalendar()[1]
    week = r['week']
    if week not in week_count:
        week_count[week] = {'delivered' : 0, 'late' : 0}
    week_count[week]['delivered'] += 1
    if r['actual_min'] > r['promised_min']:       
        week_count[week]['late'] += 1
changes = {}
rows = []
prev = None
for w in sorted(week_count):
    data = week_count[w]
    now = data['late'] * 100/ data['delivered']
    if prev is None:
        print(f"Week {w}: {data['delivered']} delivered, {data['late']} late, ({now:.1f}%), (first week)")
    else:
        changes[w] = round(now - prev,1)
        print(f"Week {w}: {data['delivered']} delivered, {data['late']} late, ({now:.1f}%), change:{now - prev:+.1f} pts ")
    rows.append({
            'week': w,
            'delivered': data['delivered'],
            'late': data['late'],
            'late_pct': round(now,1),
            'change_pts': changes.get(w, '')
            })
    prev = now

# predictions 
# mateo started in week 44 , he is new and he could be slow(but he is a parttimer)
# but mateo barely has deliveries , i guess d08 and d03
# 2 question noclue
# unkown has 9 and d99 has 12 , when compared to 350 deliveries , 9 and 12 makes less sense in late deliveries
count_by_drivers = {}
for row in delivered:
    name = row['driver_name']
    if name not in count_by_drivers:
        count_by_drivers[name] = {'deliveries': 0, 'late': 0, 'minutes':0}
    count_by_drivers[name]['deliveries'] += 1
    if row['actual_min'] > row['promised_min']:
        count_by_drivers[name]['late'] +=1
    count_by_drivers[name]['minutes'] += row['actual_min']

#print(count_by_drivers)
#print(sum(d['deliveries'] for d in count_by_drivers.values()))
league = []
for name, data in count_by_drivers.items():
    late_pct = data['late'] * 100 / data['deliveries']
    avg_min = data['minutes'] / data['deliveries']
    deliveries = data['deliveries']
    late = data['late']
    league.append({
        'driver': name, 
        'deliveries': deliveries,
        'late': late,
        'late_pct':round(late_pct,1),
        'avg_min': round(avg_min,1)
        })
deliveries_50 = [d for d in league if d['deliveries'] > 50]
ranked = sorted(deliveries_50, key=lambda x: x['late_pct'], reverse=True)
for r in ranked:
    print(f"{r['driver']:<8} {r['deliveries']:>4} {r['late']:>4} {r['late_pct']:>5.1f}% {r['avg_min']:>5.1f}")

# os.makedirs('reports', exist_ok=True)
# with open('reports/driver_league.csv', 'w', newline='') as file:
#     writer = csv.DictWriter(file, fieldnames=['driver','deliveries','late','late_pct','avg_min'])
#     writer.writeheader()
#     writer.writerows(ranked)


tomasz = [d for d in delivered if d['driver_name'] == 'Tomasz']    
tomasz_days = [d['trade_day'] for d in tomasz]                       
#print(max(tomasz_days))   

not_mateo = [d for d in delivered if d['driver_name'] != 'Mateo']     # your line 1

before = [d for d in not_mateo if 37 <= d['week'] <= 43]               # Sep–Oct
after  = [d for d in not_mateo if 45 <= d['week'] <= 48]           # Nov: you fill in

before_late = [d for d in before if d['actual_min'] > d['promised_min']]              # same late test as Level 3
after_late  = [d for d in after if d['actual_min'] > d['promised_min']]

print('Before:', len(before_late) * 100 / len(before))
print('After: ', len(after_late) * 100 / len(after))

with_mateo = after  = [d for d in delivered if 45 <= d['week'] <= 48]  
after_late_mateo  = [d for d in with_mateo if d['actual_min'] > d['promised_min']]

print('After_late_with_mateo: ', len(after_late_mateo) * 100 / len(with_mateo))

#"Late % rose from 32% to 50% even without Mateo, 
# so the main cause isn't one slow driver. 
# It started when Tomasz (the fastest driver) left on 31 Oct and wasn't replaced. 
# Fix: replace the driver; also coach Mateo (74% late)."

