"""
run_pipeline.py
- Orchestrator: fetch -> featurize -> train (optional) -> backtest -> report
Usage:
   python scripts/run_pipeline.py --mode demo
   python scripts/run_pipeline.py --mode train
   python scripts/run_pipeline.py --mode backtest
"""
import argparse
import os
from pathlib import Path
import joblib
import matplotlib.pyplot as plt

from scripts import fetch_subgraph as fetch
from scripts import featurize as fe
from scripts import train_xgb as train_mod
from scripts import backtest as bt

OUTPUT = Path(os.path.join(os.path.dirname(__file__), '..', 'output'))
OUTPUT.mkdir(parents=True, exist_ok=True)

def plot_cum_pnl(trades, outpath):
    if trades.empty:
        print("[run] no trades")
        return
    plt.figure(figsize=(8,4))
    plt.plot(trades['cum_pnl'].values, marker='o')
    plt.title('Cumulative PnL')
    plt.xlabel('trade index')
    plt.ylabel('USD')
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(outpath)
    plt.show()

def main(mode):
    df = fetch.load_data()
    X, y, df_meta = fe.build_features(df, embed_text=False)  # set True if you want text embeddings (slow)
    model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'model_xgb.joblib')
    if mode in ('train', 'demo'):
        print("[run] training model")
        model = train_mod.train(X, y)
    else:
        model = joblib.load(model_path)
    print("[run] running backtest")
    trades, net = bt.run_backtest(model, df_meta)
    print("[run] net pnl:", net)
    if not trades.empty:
        outcsv = OUTPUT / 'trades.csv'
        trades.to_csv(outcsv, index=False)
        plot_cum_pnl(trades, OUTPUT / 'cum_pnl.png')
        print("[run] saved", outcsv)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument('--mode', choices=['demo','train','backtest'], default='demo')
    args = p.parse_args()
    main(args.mode)
