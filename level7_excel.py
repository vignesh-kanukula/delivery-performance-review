from openpyxl import Workbook
from openpyxl.styles import Font
import csv
# plan :
# 1. create a empty wb = workbook()
# 2. need to append each sheet at once 
# 3. turn headers into bold headers for row1
# 4.ajust col width to 2 
# 5. save as xlsx

# predictions :
# 13 rows including header
# 14 rows 
# i didnt understand summary part 

def to_number(v):
    try:
        return float(v)
    except ValueError:
        return v

wb = Workbook()
ws = wb.active
ws.title = 'Summary'
ws2 = wb.create_sheet('Weekly')
with open('reports/weekly_trends.csv') as file:
    weeks = list(csv.DictReader(file))
    file.seek(0)
    for row in csv.reader(file):   
       ws2.append([to_number(v) for v in row])

ws3 = wb.create_sheet('Drivers')
with open('reports/driver_league.csv') as file:
    drivers = list(csv.DictReader(file))
    file.seek(0)
    for row in csv.reader(file):   
        ws3.append([to_number(v) for v in row])



delivered = sum(int(w['delivered']) for w in weeks)
late = sum(int(w['late']) for w in weeks)
late_per = round(late * 100/ delivered,1)


ws.append(['Delivery Performance Review'])
ws.append(['Period', '7 Sep - 29 Nov 2026'])
ws.append(['Deliveries analysed', delivered])
ws.append(['Late deliveries', late])
ws.append(['Late % ', late_per])
ws.append(['Mean / median minutes', '32.2/ 31'])
ws.append([])                                  

ws.append(['Key findings'])
ws.append([1, 'Late deliveries rose from about 33% to 52% from the last week of October'])
ws.append([2, 'Its team-wide rose, since Tomasz left on 31-October.'])
ws.append([3,'Zone-D: 78% of the deliveries are late, which is affecting over all service of the shop'])
ws.append([4,'Weekends rush(5pm-10pm) needs to be reajusted, most late deliveries happen this time.'])
ws.append([])
ws.append(['Recommendations'])
ws.append([1, 'New driver needs training!'])
ws.append([2,'Zone D: (promised time is to tight) Avg time is 45 minutes when promised time is 40 minutes. need new promise time for this zone.'])
ws.append([3,'need to hire more drivers for rush times.'])

bold = Font(bold=True)

# bold the header row of each data sheet
for sheet in (ws2, ws3):
    for cell in sheet[1]:          # sheet[1] = row 1 (all its cells)
        cell.font = bold

# bold the titles on the Summary sheet
ws['A1'].font = Font(bold=True, size=14)    # bigger title
# also bold the 'Key findings' and 'Recommendations' cells (which rows are they?)

# column widths (roughly the number of characters)
ws.column_dimensions['A'].width = 25
ws.column_dimensions['B'].width = 90
for sheet in (ws2, ws3):
    for col in ('A', 'B', 'C', 'D', 'E', 'F'):
        sheet.column_dimensions[col].width = 14

wb.save('reports/delivery_review.xlsx')

print(ws2.max_row, ws3.max_row)