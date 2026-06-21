"""
backtest.py
- Backtest simple value-betting strategy and a Kelly-based sizing
- Simulates slippage as function of trade size and market liquidity (very approximate)
"""
import os
import numpy as np
import pandas as pd
import joblib

MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'models', 'model_xgb.joblib')

def predict_probs(model, X):
    return model.predict_proba(X)[:,1]

def kelly_fraction(edge, odds):
    # Simplified continuous Kelly for binary: f* = edge / (odds_variance)
    # Here odds = price, edge = p_hat - market_price
    # Use clipping and safety
    f = np.clip(edge / (odds * (1 - odds) + 1e-6), -1, 1)
    return np.maximum(0, f)

def simulate_slippage(trade_size_usd, volume_24h):
    # naive slippage model: larger trade relative to volume => higher slippage fraction
    if volume_24h <= 0:
        return 0.10  # high slippage
    ratio = trade_size_usd / (volume_24h + 1e-9)
    return np.minimum(0.2, 0.005 + 2.0 * ratio)  # between ~0.5% and 20%

def run_backtest(model, df_meta, bankroll=1000.0, threshold=0.03, fee_rate=0.001):
    X = df_meta.filter(regex='^(market_price|volume_24h|days_to_resolution|momentum|txt_)')
    probs = predict_probs(model, X)
    df = df_meta.copy()
    df['pred_prob'] = probs
    df['market_price'] = df['market_price'].astype(float)
    df['edge'] = df['pred_prob'] - df['market_price']
    # decide trades where edge > threshold
    df['signal'] = (df['edge'] > threshold)
    trades = []
    cash = bankroll
    for _, row in df.iterrows():
        if not row['signal']:
            continue
        # sizing: fraction of bankroll via Kelly
        f = kelly_fraction(row['edge'], row['market_price'])
        trade_usd = cash * f
        if trade_usd <= 0:
            continue
        slippage = simulate_slippage(trade_usd, row.get('volume_24h', 0.0))
        effective_price = row['market_price'] * (1 + slippage)
        fee = trade_usd * fee_rate
        cost = trade_usd + fee
        # compute PnL given final outcome
        if row.get('final_outcome', 0) == 1:
            pnl = (1.0 - effective_price) * (trade_usd / effective_price) - fee
        else:
            pnl = - trade_usd - fee
        trades.append({
            'market_id': row['market_id'],
            'pred_prob': row['pred_prob'],
            'market_price': row['market_price'],
            'edge': row['edge'],
            'trade_usd': trade_usd,
            'slippage': slippage,
            'fee': fee,
            'pnl': pnl
        })
        cash += pnl
        # risk cap
        if cash <= 0:
            break
    trades_df = pd.DataFrame(trades)
    trades_df['cum_pnl'] = trades_df['pnl'].cumsum()
    return trades_df, cash - bankroll

if __name__ == "__main__":
    import scripts.fetch_subgraph as fetch
    import scripts.featurize as fe
    df = fetch.load_data()
    X, y, meta = fe.build_features(df, embed_text=False)
    model = joblib.load(MODEL_PATH)
    trades, net = run_backtest(model, meta)
    print("Net PnL:", net)
    print(trades.head())
