"""
mm_bot.py (skeleton)
- Market-making: place quotes around model-implied probability with inventory control.
- This is a skeleton that computes desired bid/ask but does NOT submit txns.
"""
import numpy as np

def compute_quote(p_model, spread_base=0.02, inventory_factor=0.5, position=0.0, max_spread=0.2):
    # adjust spread by uncertainty (simple)
    spread = spread_base + inventory_factor * position
    spread = np.clip(spread, 0.0, max_spread)
    bid = np.clip(p_model - spread/2, 0.001, 0.999)
    ask = np.clip(p_model + spread/2, 0.001, 0.999)
    return bid, ask

if __name__ == "__main__":
    print(compute_quote(0.6, position=0.1))
