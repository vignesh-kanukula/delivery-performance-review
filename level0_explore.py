from collections import Counter
import csv

with open('deliveries_q4.csv') as file:
    deliveries = list(csv.DictReader(file))

print(type(deliveries))# list
print(len(deliveries)) # 3701
#print(deliveries[:5])#
# [{'delivery_id': '100001', 'order_time': '07/09/2026 12:17', 'driver_id': 'D04', 'zone': 'A', 'promised_min': '30', 'actual_min': '19', 'status': 'delivered'}, 
# {'delivery_id': '100002', 'order_time': '07/09/2026 13:27', 'driver_id': 'D01', 'zone': 'A', 'promised_min': '30', 'actual_min': '14', 'status': 'delivered'}, 
# {'delivery_id': '100003', 'order_time': '07/09/2026 19:01', 'driver_id': 'D09', 'zone': 'A', 'promised_min': '30', 'actual_min': '21', 'status': 'delivered'}, 
# {'delivery_id': '100004', 'order_time': '07/09/2026 19:51', 'driver_id': 'D01', 'zone': 'C', 'promised_min': '40', 'actual_min': '32', 'status': 'delivered'},
#  {'delivery_id': '100005', 'order_time': '07/09/2026 18:17', 'driver_id': 'D03', 'zone': 'A', 'promised_min': '30', 'actual_min': '24', 'status': 'delivered '}]
s = [r['status'] for r in deliveries]
print(Counter(s))
# Counter({'delivered': 3424, 'cancelled': 153, 'refunded': 64, 'Delivered': 22, 'DELIVERED': 16, ' delivered': 12, 'delivered ': 10})
d = [r['driver_id'] for r in deliveries]
print(Counter(d))
#Counter({'D08': 350, 'D03': 346, 'D12': 334, 'D11': 333, 'D04': 331, 'D02': 331, 'D09': 323, 'D06': 318, 'D01': 315, 'D05': 305, 'D07': 217, 'D10': 177, 'D99': 12, '': 9})
z = [r['zone'] for r in deliveries]
print(Counter(z))
# Counter({'A': 1296, 'B': 1104, 'C': 809, 'D': 492})
a = [r for r in deliveries if not r['actual_min'].isdigit()]
values = [r['actual_min'] for r in a]
print(len(a))# 35
print(Counter(values))
#Counter({'': 25, 'n/a': 5, 'late': 2, '-5': 2, '?': 1})
odd = [r['order_time'] for r in deliveries if len(r['order_time']) !=16]
print(len(odd))
print(Counter(odd))


