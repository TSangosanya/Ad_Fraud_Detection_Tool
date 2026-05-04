import random, time, requests
from datetime import datetime
from collections import defaultdict

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Safari/605.1.15",
    "Mozilla/5.0 (Linux; Android 13; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone14,3; U; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/602.1.50 (KHTML, like Gecko) Version/10.0 Mobile/19A346 Safari/602.1",
    "Mozilla/5.0 (iPad; CPU OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:120.0) Gecko/20100101 Firefox/120.0",
    "Mozilla/5.0 (Windows NT 10.0; Trident/7.0; rv:11.0) like Gecko",
    "Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Vivaldi/6.2.3105.58"
]

GEOLOCATIONS = [
    ("United States", "New York"), ("United States", "Los Angeles"),
    ("United Kingdom", "London"), ("United Kingdom", "Manchester"),
    ("Canada", "Toronto"), ("Canada", "Vancouver"),
    ("Australia", "Sydney"), ("Australia", "Melbourne"),
    ("China", "Beijing"), ("Russia", "Moscow"), ("India", "Mumbai"),
    ("Brazil", "São Paulo"), ("Vietnam", "Hanoi"), ("Indonesia", "Jakarta"),
    ("Pakistan", "Karachi"), ("Nigeria", "Lagos"), ("Turkey", "Istanbul"),
    ("Iran", "Tehran"), ("Egypt", "Cairo"), ("Philippines", "Manila")
]

SPEEDS = {
    "sus": [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.1, 0.15, 0.2, 0.25],
    "normal": [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.5, 1.8, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 7.0]
}

HIGH_RISK_COUNTRIES = ["China", "Russia", "India", "Brazil", "Vietnam",
                      "Indonesia", "Pakistan", "Nigeria", "Turkey",
                      "Iran", "Egypt", "Philippines"]

AD_IDS = ["AD_1", "AD_2", "AD_3", "AD_4"]

ip_pool = []
sessions = defaultdict(list)

def get_ip(sus):
    if sus and random.random() < 0.25 and ip_pool:
        return random.choice(ip_pool[-10:])
    ip = f"104.{random.randint(10, 99)}.{random.randint(1, 255)}.{random.randint(1, 255)}" if sus else f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"
    ip_pool.append(ip)
    return ip

def get_session(ip, sus):
    if sus and ip in sessions and random.random() < 0.4:
        return random.choice(sessions[ip])
    session = f"sess_{random.randint(1000, 9999)}" if sus else ''.join(
        random.choices('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=16))
    sessions[ip].append(session)
    return session

def get_location(sus):
    if sus and random.random() < 0.2:
        return random.choice([loc for loc in GEOLOCATIONS if loc[0] in HIGH_RISK_COUNTRIES])
    return random.choice(GEOLOCATIONS)

def send_click(ad_id, ip, agent, session, loc, speed):
    requests.post("http://localhost:8000/track_click/", json={
        "ad_id": ad_id, "ip_address": ip, "userAgent": agent,
        "sessionId": session, "geolocation": loc, "click_speed": speed,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    })

def simulate_click():
    # Increase suspicious rate to 25% and add borderline cases
    is_suspicious = random.random() < 0.25
    ip = get_ip(is_suspicious)

    if is_suspicious:
        # 40% of suspicious clicks will be "harder to detect"
        if random.random() < 0.4:
            # Borderline cases - mix of suspicious and normal traits
            click_data = {
                "ad_id": random.choice(AD_IDS),
                "ip_address": ip,
                "userAgent": random.choice(USER_AGENTS),
                "sessionId": get_session(ip, True),
                "geolocation": random.choice([
                    loc for loc in GEOLOCATIONS
                    if loc[0] in HIGH_RISK_COUNTRIES  # Still high-risk country
                ]),
                "click_speed": random.uniform(0.25, 0.35),  # Near threshold
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
            }
        else:
            # Classic obvious fraud patterns
            click_data = {
                "ad_id": random.choice(AD_IDS),
                "ip_address": ip,
                "userAgent": random.choice(USER_AGENTS),
                "sessionId": get_session(ip, True),
                "geolocation": random.choice([
                    loc for loc in GEOLOCATIONS
                    if loc[0] in HIGH_RISK_COUNTRIES
                ]),
                "click_speed": random.choice(SPEEDS["sus"]),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
            }

        requests.post("http://localhost:8000/track_click/", json=click_data)
        time.sleep(random.uniform(0.1, 0.5))
    else:
        # Normal click
        send_click(
            random.choice(AD_IDS), ip, random.choice(USER_AGENTS),
            get_session(ip, False), get_location(False),
            random.choice(SPEEDS["normal"])
        )
        time.sleep(random.uniform(0.5, 3.0))

for i in range(500):
    simulate_click()