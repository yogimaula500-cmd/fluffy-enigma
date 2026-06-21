Project: polymarket-quant-advanced (prototype educational)
Tujuan: Demo pipeline AI+quant untuk prediction markets (Polymarket-style).

Fitur utama:
- Fetcher GraphQL untuk Polymarket subgraph/API (env POLY_SUBGRAPH_URL)
- Feature engineering: price/volume momentum + text embedding (sentence-transformers)
- Train XGBoost model + calibration
- Backtester yang memperhitungkan fee, slippage, position sizing (Kelly)
- Market‑making skeleton & execution stub (web3) untuk testnet
- Dockerfile + .env.example

WARNING:
- Hanya contoh; tidak untuk dipakai di mainnet tanpa audit.
- Test dulu di testnet / sandbox.

Cara cepat menjalankan (lokal):
1) Buat virtualenv & aktifkan:
   python -m venv venv
   source venv/bin/activate   # mac/linux
   venv\Scripts\activate      # windows

2) Pasang dependensi:
   pip install -r requirements.txt

3) Copy .env.example -> .env dan isi POLY_SUBGRAPH_URL (atau biarkan kosong untuk demo sample)
   cp .env.example .env

4) Jalankan demo end-to-end (menggunakan sample data bila subgraph gak diset):
   python scripts/run_pipeline.py --mode demo

5) Untuk training ulang / backtest terpisah:
   python scripts/train_xgb.py
   python scripts/backtest.py

Output:
- models/model_xgb.joblib
- output/trades_*.csv
- output/cum_pnl_*.png

Untuk live/testnet execution (TIDAK DIREKOMENDASIKAN tanpa pengujian):
- Set POLY_RPC_URL, PRIVATE_KEY (tes), CONTRACT_ADDRESS dan gunakan mode --mode paper (paper trading) atau --mode live (JANGAN live tanpa audit).
