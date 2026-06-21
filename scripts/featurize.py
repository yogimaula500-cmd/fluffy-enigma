"""
featurize.py
- Build features per market (use last snapshot before resolution)
- Include: market_price, momentum, vol, days_to_resolution, text embedding of title
"""
import os
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
MODEL = None

def load_text_model():
    global MODEL
    if MODEL is None:
        MODEL = SentenceTransformer('all-MiniLM-L6-v2')  # small & fast
    return MODEL

def last_snapshot_per_market(df):
    if 'market_id' in df.columns and 'timestamp' in df.columns:
        df_sorted = df.sort_values(['market_id', 'timestamp'])
        df_last = df_sorted.groupby('market_id').last().reset_index()
        return df_last
    return df

def add_momentum(df):
    # naive: price change over last two snapshots
    df_sorted = df.sort_values(['market_id', 'timestamp'])
    prev = df_sorted.groupby('market_id')['market_price'].shift(1)
    df_sorted['price_prev'] = prev
    df_sorted['momentum'] = (df_sorted['market_price'] - df_sorted['price_prev']).fillna(0)
    return df_sorted

def embed_titles(df, batch_size=64):
    if 'title' not in df.columns:
        df['title'] = ''
    model = load_text_model()
    texts = df['title'].fillna('').tolist()
    embs = model.encode(texts, batch_size=batch_size, show_progress_bar=False)
    emb_df = pd.DataFrame(embs, index=df.index).add_prefix('txt_')
    df = pd.concat([df.reset_index(drop=True), emb_df.reset_index(drop=True)], axis=1)
    return df

def build_features(df, embed_text=True):
    df = df.copy()
    df = add_momentum(df)
    df = last_snapshot_per_market(df)
    # fill defaults
    for c in ['market_price', 'volume_24h', 'days_to_resolution', 'final_outcome']:
        if c not in df.columns:
            df[c] = 0
    if embed_text:
        df = embed_titles(df)
    # Select numeric features
    feature_cols = ['market_price', 'volume_24h', 'days_to_resolution', 'momentum'] + [c for c in df.columns if c.startswith('txt_')]
    X = df[feature_cols].fillna(0).astype(float)
    y = df['final_outcome'].fillna(0).astype(int)
    return X, y, df

if __name__ == "__main__":
    import scripts.fetch_subgraph as f
    df = f.load_data()
    X, y, meta = build_features(df, embed_text=False)
    print("X shape:", X.shape)
