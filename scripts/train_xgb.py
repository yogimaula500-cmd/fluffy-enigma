"""
train_xgb.py
- Train XGBoost classifier and calibrate probabilities.
- Saves model to models/model_xgb.joblib
"""
import os
import joblib
from sklearn.calibration import CalibratedClassifierCV
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

MODEL_DIR = os.path.join(os.path.dirname(__file__), '..', 'models')
os.makedirs(MODEL_DIR, exist_ok=True)

def train(X, y):
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, stratify=y if y.sum()>0 else None, random_state=42)
    clf = XGBClassifier(n_estimators=200, max_depth=4, use_label_encoder=False, eval_metric='logloss', random_state=42)
    calibrated = CalibratedClassifierCV(clf, method='isotonic', cv=3)
    pipeline = Pipeline([('scaler', StandardScaler()), ('clf', calibrated)])
    pipeline.fit(X_train, y_train)
    joblib.dump(pipeline, os.path.join(MODEL_DIR, 'model_xgb.joblib'))
    print("[train] model saved")
    return pipeline

if __name__ == "__main__":
    import scripts.fetch_subgraph as fetch
    import scripts.featurize as fe
    df = fetch.load_data()
    X, y, meta = fe.build_features(df, embed_text=False)  # faster demo without embeddings
    model = train(X, y)
