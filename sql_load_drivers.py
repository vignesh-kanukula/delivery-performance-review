import sqlite3
import csv


conn = sqlite3.connect('deliveries.db')
conn.execute('DROP TABLE IF EXISTS drivers')       
conn.execute('''
    CREATE TABLE drivers (
        driver_id TEXT,name TEXT, contract TEXT, start_date TEXT
    )
''')

with open('drivers.csv') as file:
    drivers = list(csv.DictReader(file))
rows = []
for d in drivers:
    rows.append((
        d['driver_id'],
        d['name'],
        d['contract'],
        d['start_date']
    ))

conn.executemany('INSERT INTO drivers VALUES (?,?,?,?)', rows)
conn.commit()
print(conn.execute('SELECT COUNT(*) FROM drivers').fetchone())
print(conn.execute('SELECT COUNT(*) FROM deliveries').fetchone())
conn.close()
