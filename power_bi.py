import os,sqlite3,csv
conn = sqlite3.connect('deliveries.db')
os.makedirs('power_bi', exist_ok=True)

for table in ['deliveries', 'drivers']:
    cur = conn.execute(f'SELECT * FROM {table}')
    names = [col[0] for col in cur.description]
    rows = cur.fetchall()

    with open(f'power_bi/{table}.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(names)
        writer.writerows(rows)

    print(table,len(rows))
conn.close()