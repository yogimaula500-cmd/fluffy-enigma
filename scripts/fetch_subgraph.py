"""
fetch_subgraph.py
- Fetch historical market snapshots from a GraphQL subgraph endpoint.
- If POLY_SUBGRAPH_URL not set, fall back to local sample CSV.
"""
import os
import requests
import pandas as pd
from dotenv import load_dotenv
load_dotenv()
POLY_URL = os.getenv("POLY_SUBGRAPH_URL")
SAMPLE = os.path.join(os.path.dirname(__file__), '..', 'data', 'sample_markets.csv')

GRAPHQL_QUERY = """
query($first:Int, $skip:Int) {
  marketSnapshots(first:$first, skip:$skip, orderBy: timestamp, orderDirection: asc) {
    market {
      id
      title
      category
      resolution
    }
    timestamp
    price
    volume
    daysToResolution
    outcome
  }
}
"""

def fetch_from_subgraph(url, batch=1000, max_rows=5000):
    rows = []
    skip = 0
    while True:
        r = requests.post(url, json={'query': GRAPHQL_QUERY, 'variables': {'first': batch, 'skip': skip}}, timeout=15)
        r.raise_for_status()
        data = r.json()
        snaps = data.get('data', {}).get('marketSnapshots', [])
        if not snaps:
            break
        for s in snaps:
            rows.append({
                'market_id': s['market']['id'],
                'title': s['market'].get('title'),
                'category': s['market'].get('category'),
                'timestamp': s['timestamp'],
                'market_price': float(s['price']) if s['price'] is not None else None,
                'volume_24h': float(s['volume']) if s['volume'] is not None else 0.0,
                'days_to_resolution': float(s['daysToResolution']) if s['daysToResolution'] is not None else None,
                'final_outcome': int(s['outcome']) if s['outcome'] is not None else None
            })
        skip += batch
        if len(rows) >= max_rows:
            break
    df = pd.DataFrame(rows)
    if not df.empty:
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s', origin='unix', errors='coerce')
    return df

def load_data():
    if POLY_URL:
        try:
            print("[fetch] fetching from subgraph:", POLY_URL)
            df = fetch_from_subgraph(POLY_URL)
            if df is not None and not df.empty:
                print(f"[fetch] got {len(df)} rows")
                return df
            print("[fetch] empty result, falling back to sample")
        except Exception as e:
            print("[fetch] subgraph fetch error:", e)
    print("[fetch] loading local sample")
    df = pd.read_csv(SAMPLE, parse_dates=['timestamp'])
    return df

if __name__ == "__main__":
    df = load_data()
    print(df.head())
