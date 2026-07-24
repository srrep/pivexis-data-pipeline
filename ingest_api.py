import requests
import psycopg2

# 1. Fetch live payload from Public API
url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum&vs_currencies=usd&include_24hr_vol=true"
response = requests.get(url)
data = response.json()

# 2. Connect to local PostgreSQL Docker instance
conn = psycopg2.connect(
    host="localhost",
    database="postgres",
    user="postgres",
    password="ExecutivePass123!",
    port="5432"
)
cursor = conn.cursor()

# 3. Create Table if it doesn't exist
cursor.execute("""
    CREATE TABLE IF NOT EXISTS crypto_metrics (
        asset VARCHAR(50) PRIMARY KEY,
        price_usd NUMERIC,
        volume_24h NUMERIC,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
""")

# 4. Parse JSON payload and insert/upsert records
for asset, metrics in data.items():
    cursor.execute("""
        INSERT INTO crypto_metrics (asset, price_usd, volume_24h)
        VALUES (%s, %s, %s)
        ON CONFLICT (asset) DO UPDATE 
        SET price_usd = EXCLUDED.price_usd, 
            volume_24h = EXCLUDED.volume_24h,
            last_updated = CURRENT_TIMESTAMP;
    """, (asset, metrics['usd'], metrics['usd_24h_vol']))

conn.commit()
cursor.close()
conn.close()
print("Pipeline Execution Successful: API Payload written to PostgreSQL!")

