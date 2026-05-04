import sqlite3

# NAME OF DATABSE
DB_FILE = "click_data.db"

def create_db():
    # CONNECTS TO SQLLITE
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # CREATES THE TABLE WHERE THE DATA WILL BE STORED
    c.execute(''' 
        CREATE TABLE IF NOT EXISTS clicks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ad_id TEXT,
            timestamp TEXT,
            ip_address TEXT,
            country TEXT,  
            city TEXT,    
            user_agent TEXT,
            session_id TEXT,
            click_speed REAL
        )
    ''')

    # ADDS THE CHANGES & CLOSES
    conn.commit()
    conn.close()

# INSERTS THE VALUES FROM THE CLIKC DATA INTO THE DB
def insert_click(ad_id, timestamp, ip_address, country, city, user_agent, session_id, click_speed):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO clicks (ad_id, timestamp, ip_address, country, city, user_agent, session_id, click_speed)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (ad_id, str(timestamp), ip_address, country, city, user_agent, session_id, click_speed))
    conn.commit()
    conn.close()