from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import db, requests, time, logging

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"],
                   allow_headers=["*"])
logging.basicConfig(level=logging.INFO)
db.create_db()

user_last_click_time = {}

#GETS LOCATION FROM THE IP ADDRESS FOUND
def get_geolocation(ip):
    try:
        data = requests.get(f"https://ipinfo.io/{ip}/json", timeout=2).json()
        return data.get("country", "Unknown"), data.get("city", "Unknown")
    except:
        return "Unknown", "Unknown"

#COLLECTS THE DATA FROM THE CLICKS
@app.post("/track_click/")
async def track_click(request: Request):
    data = await request.json()
    ip = data.get("ip_address")
    user_last_click_time[ip] = time.time()

    country, city = get_geolocation(ip)
    db.insert_click(
        data.get("ad_id"), datetime.now(), ip, country, city,
        data.get("userAgent", "Unknown"), data.get("sessionId", "Unknown"),
        data.get("click_speed", 0)
    )
    return {"status": "click recorded"}