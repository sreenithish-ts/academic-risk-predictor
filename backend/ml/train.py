import numpy as np
import pandas as pd
import pickle, os, json
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, f1_score
import xgboost as xgb

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
SCALER_PATH = os.path.join(os.path.dirname(__file__), "scaler.pkl")

FEATURES = ["attendance_pct", "ia1", "ia2", "ia3", "assignment_rate",
            "ia_trend", "att_trend", "submission_trend"]

def generate_training_data(n=500):
    np.random.seed(42)
    data = []
    for _ in range(n):
        att   = np.random.uniform(40, 100)
        ia1   = np.random.uniform(20, 100)
        ia2   = np.random.uniform(20, 100)
        ia3   = np.random.uniform(20, 100)
        asgn  = np.random.uniform(30, 100)
        ia_tr = ia2 - ia1 + np.random.normal(0, 3)
        at_tr = np.random.uniform(-15, 10)
        sub_t = np.random.uniform(-20, 10)

        # Rule-based risk label for ground truth
        risk = 0
        if att < 60:           risk += 40
        elif att < 75:         risk += 20
        if (ia1 + ia2) / 2 < 45: risk += 30
        elif (ia1 + ia2) / 2 < 60: risk += 15
        if asgn < 50:          risk += 20
        elif asgn < 65:        risk += 10
        if ia_tr < -10:        risk += 10
        if at_tr < -10:        risk += 10

        risk = min(max(risk + np.random.normal(0, 5), 0), 100)
        label = 2 if risk >= 70 else (1 if risk >= 40 else 0)
        data.append([att, ia1, ia2, ia3, asgn, ia_tr, at_tr, sub_t, label])

    df = pd.DataFrame(data, columns=FEATURES + ["label"])
    return df

def train_models():
    df = generate_training_data(600)
    X, y = df[FEATURES].values, df["label"].values
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s  = scaler.transform(X_test)

    # XGBoost
    xgb_model = xgb.XGBClassifier(n_estimators=150, max_depth=5, learning_rate=0.1,
                                    use_label_encoder=False, eval_metric="mlogloss",
                                    random_state=42)
    xgb_model.fit(X_train_s, y_train)

    # Random Forest
    rf_model = RandomForestClassifier(n_estimators=150, max_depth=6, random_state=42)
    rf_model.fit(X_train_s, y_train)

    xgb_acc = accuracy_score(y_test, xgb_model.predict(X_test_s))
    rf_acc  = accuracy_score(y_test, rf_model.predict(X_test_s))
    f1_xgb  = f1_score(y_test, xgb_model.predict(X_test_s), average="weighted")

    print(f"XGBoost Accuracy: {xgb_acc:.3f} | RF Accuracy: {rf_acc:.3f} | F1: {f1_xgb:.3f}")

    bundle = {
        "xgb": xgb_model,
        "rf": rf_model,
        "scaler": scaler,
        "accuracy": {"xgb": round(xgb_acc * 100, 1), "rf": round(rf_acc * 100, 1), "f1": round(f1_xgb, 3)},
        "features": FEATURES
    }

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(bundle, f)
    print(f"Models saved to {MODEL_PATH}")
    return bundle

def load_models():
    if not os.path.exists(MODEL_PATH):
        print("No saved model found — training now...")
        return train_models()
    with open(MODEL_PATH, "rb") as f:
        return pickle.load(f)

if __name__ == "__main__":
    train_models()
