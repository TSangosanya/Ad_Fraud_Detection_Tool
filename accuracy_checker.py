import sqlite3

# FRAUD DETECTION RULES IN DETECTION.PY SCRIPT
FRAUD_RULES = {
    'high_risk_countries': [
        'China', 'Russia', 'India', 'Brazil', 'Vietnam',
        'Indonesia', 'Pakistan', 'Nigeria', 'Turkey',
        'Iran', 'Egypt', 'Philippines'
    ],
    'max_speed': 0.3,
    'max_clicks_per_ip': 5,
    'max_clicks_per_session': 3
}

# RUNS THE ACCURACY CHECK
def main():
    print("\nRunning fraud detection accuracy check...\n")

    # Connect to the database
    db = connect_to_db()
    if not db:
        return

    # Get all the click data we need
    clicks = get_clicks(db)
    if not clicks:
        db.close()
        return

    # Analyze and compare the results
    results = analyze_clicks(clicks)

    # Show the final report
    show_report(results)

    db.close()
    print("\nDone! Report complete.\n")

# CONNECT TO DATABSE
def connect_to_db():
    try:
        return sqlite3.connect("click_data.db")
    except Exception as e:
        print(f"Couldn't connect to database: {e}")
        return None

# GETS CLICKS RECORD
def get_clicks(db):
    try:
        country_params = ','.join(['?'] * len(FRAUD_RULES['high_risk_countries']))

        # The main query that gets all the data we need
        query = f"""
        SELECT 
            ad_id, ip_address, session_id, country, 
            click_speed, timestamp,
            /* What we consider actual fraud */
            CASE 
                WHEN ip_address LIKE '104.%' OR 
                     click_speed < 0.3 OR 
                     country IN ({country_params})
                THEN 1 ELSE 0 
            END as actual_fraud,
            /* What our detection script would flag */
            click_speed < ? as speed_flag,
            country IN ({country_params}) as country_flag,
            (SELECT COUNT(*) FROM clicks c 
             WHERE c.ip_address = clicks.ip_address) > ? as ip_flag,
            (SELECT COUNT(*) FROM clicks c 
             WHERE c.session_id = clicks.session_id) > ? as session_flag
        FROM clicks
        """

        # Combine all parameters needed for the query
        params = FRAUD_RULES['high_risk_countries'] + \
                 [FRAUD_RULES['max_speed']] + \
                 FRAUD_RULES['high_risk_countries'] + \
                 [FRAUD_RULES['max_clicks_per_ip'], FRAUD_RULES['max_clicks_per_session']]

        cursor = db.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()

    except Exception as e:
        print(f"Error getting click data: {e}")
        return None

# COMPARES THE DETETCTION
def analyze_clicks(clicks):
    results = {
        'total': len(clicks),
        'actual_fraud': 0,
        'detected_fraud': 0,
        'false_alarms': 0,
        'campaigns': {}
    }

    for click in clicks:
        campaign = click[0]

        # Set up tracking for new campaigns
        if campaign not in results['campaigns']:
            results['campaigns'][campaign] = {
                'total': 0,
                'actual': 0,
                'caught': 0,
                'false_flags': 0
            }

        # Count this click
        results['campaigns'][campaign]['total'] += 1

        # Check if it's actually fraud
        if click[6]:  # actual_fraud column
            results['actual_fraud'] += 1
            results['campaigns'][campaign]['actual'] += 1

            # Check if we detected it
            if click[7] or click[8] or click[9] or click[10]:  # our flags
                results['detected_fraud'] += 1
                results['campaigns'][campaign]['caught'] += 1
        else:
            # Check for false alarms
            if click[7] or click[8] or click[9] or click[10]:
                results['false_alarms'] += 1
                results['campaigns'][campaign]['false_flags'] += 1

    return results

#PRINTS REPORT
def show_report(results):
    print("\n=== Fraud Detection Accuracy Report ===")
    print(f"\nTotal clicks checked: {results['total']}")
    print(f"Actual fraud found: {results['actual_fraud']}")
    print(f"Fraud detected: {results['detected_fraud']}")
    print(f"False alarms: {results['false_alarms']}")

    if results['actual_fraud'] > 0:
        print(f"\nDetection rate: {results['detected_fraud'] / results['actual_fraud']:.1%}")

    for campaign, stats in results['campaigns'].items():
        print(f"\nCampaign {campaign}:")
        print(f"- Total: {stats['total']}")
        print(f"- Actual fraud: {stats['actual']}")
        print(f"- Detected: {stats['caught']}")
        print(f"- False flags: {stats['false_flags']}")

        if stats['actual'] > 0:
            print(f"- Detection rate: {stats['caught'] / stats['actual']:.1%}")

if __name__ == "__main__":
    main()