# THIS SCRIPT ALLOWS US TO CHECK THE DATABSE TO SEE FULL RESULTS
#---------------------------------------------------------------
import sqlite3

# CONNECT TO DATABSE
conn = sqlite3.connect('click_data.db')
c = conn.cursor()

# SELECTS ALL THE RESULST FROM THE DATABASE
c.execute("SELECT * FROM clicks")

# GATHERS ALL THE RESULTS
rows = c.fetchall()

# PRINT RESULTS
for row in rows:
    print(row)

# CLOSES CONNECTION
conn.close()

# python -m uvicorn backend:app --reload --log-level debug