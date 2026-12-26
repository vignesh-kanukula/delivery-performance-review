What the Counters show you. Put these in DATA NOTES, in your own words:

Status: 7 spellings, of which 5 are "delivered" (Delivered, DELIVERED, ' delivered', 'delivered '). If you filtered on == 'delivered' without cleaning, you'd lose 60 rows silently.
driver_id: D99 (12 rows) isn't in the drivers file, and blank (9 rows).
Zone: clean, with only 4 values. A falls to D (1296 → 492).
Something odd to note, not explain yet: most drivers have 300–350 rows, but D07 has 217 and D10 has 177. Why would two drivers have far fewer? may be d07 and d10 are the partime drivers  (You'll check it in Level 5.)

actual_min : 25 balnks, 8 text, 2 negative , very large values need range check 
order time: 3 blanks , there are some dates which needs pasring with strftime to filter out from oiginal time

