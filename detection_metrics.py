# THIS SCRIPT EXAMINES THE CLICKS AND CHECKS WHETHER THEY ARE SUSPICIOUS  - PRINTING RESULTS AT THE END
#------------------------------------------------------------------------------------------------------

DB_FILE = "click_data.db"

def analyze():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # THRESHOLDS
    SPEED_LIMIT = 0.3
    IP_LIMIT = 5
    SESSION_LIMIT = 3

    #HIGH-RISK COUNTRIES
    RISK_COUNTRIES = ["China", "Russia", "India", "Brazil", "Vietnam",
                      "Indonesia", "Pakistan", "Nigeria", "Turkey",
                      "Iran", "Egypt", "Philippines"]

    # GETS CLICK INFORMATION FROM DATABASE
    c.execute("SELECT ad_id, ip_address, session_id, country, click_speed, timestamp FROM clicks")
    clicks = c.fetchall()

    # STARTS TRACKING
    ad_stats = {}
    ip_counts = {}
    session_counts = {}
    ip_timestamps = {}

    for click in clicks:
        ad_id, ip, session, country, speed, ts = click
        dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S.%f")

        # Initialize stats if needed
        if ad_id not in ad_stats:
            ad_stats[ad_id] = {"total": 0, "sus": 0, "reasons": {}}

        ad_stats[ad_id]["total"] += 1
        reasons = []

        # Check each fraud indicator
        if float(speed) < SPEED_LIMIT:
            reasons.append("fast_click")

        ip_counts[ip] = ip_counts.get(ip, 0) + 1
        if ip_counts[ip] > IP_LIMIT:
            reasons.append("ip_reuse")

        session_counts[session] = session_counts.get(session, 0) + 1
        if session_counts[session] > SESSION_LIMIT:
            reasons.append("session_reuse")

        if country in RISK_COUNTRIES:
            reasons.append("high_risk_country")

        if ip in ip_timestamps:
            time_diff = (dt - ip_timestamps[ip]).total_seconds() / 60
            if time_diff < IP_LIMIT:
                reasons.append("click_burst")
        ip_timestamps[ip] = dt

        # Update stats if suspicious
        if reasons:
            ad_stats[ad_id]["sus"] += 1
            for reason in reasons:
                ad_stats[ad_id]["reasons"][reason] = ad_stats[ad_id]["reasons"].get(reason, 0) + 1

    # PRINT RESULTS
    print("AD CLICK REPORT")
    print("*" * 15)
    for ad_id, stats in ad_stats.items():
        percenatge = (stats["sus"] / stats["total"]) * 100
        print(f"{ad_id}: {stats['sus']}/{stats['total']} suspicious ({percenatge:.2f}%)")
        print("-" * 31)

    conn.close()

analyze()