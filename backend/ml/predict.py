import numpy as np
import shap, json
from ml.train import load_models, FEATURES

_bundle = None

def get_bundle():
    global _bundle
    if _bundle is None:
        _bundle = load_models()
    return _bundle

def predict(att: float, ia1: float, ia2: float, ia3: float,
            asgn: float, ia_trend: float = 0.0,
            att_trend: float = 0.0, sub_trend: float = 0.0):
    bundle = get_bundle()
    scaler = bundle["scaler"]
    xgb    = bundle["xgb"]
    rf     = bundle["rf"]

    X = np.array([[att, ia1, ia2, ia3, asgn, ia_trend, att_trend, sub_trend]])
    Xs = scaler.transform(X)

    # Ensemble: average class probabilities
    p_xgb = xgb.predict_proba(Xs)[0]
    p_rf  = rf.predict_proba(Xs)[0]
    p_avg = (p_xgb + p_rf) / 2

    label = int(np.argmax(p_avg))
    confidence = float(p_avg[label])

    # Composite risk score (0–100)
    score = float(p_avg[2] * 100 * 0.7 + p_avg[1] * 100 * 0.35)
    score = max(0.0, min(100.0, score))

    return score, label

def explain(att: float, ia1: float, ia2: float, ia3: float,
            asgn: float, ia_trend: float = 0.0,
            att_trend: float = 0.0, sub_trend: float = 0.0):
    bundle = get_bundle()
    scaler = bundle["scaler"]
    xgb    = bundle["xgb"]

    X = np.array([[att, ia1, ia2, ia3, asgn, ia_trend, att_trend, sub_trend]])
    Xs = scaler.transform(X)

    explainer   = shap.TreeExplainer(xgb)
    shap_values = explainer.shap_values(Xs)

    # Take values for the "high risk" class (index 2)
    if isinstance(shap_values, list):
        sv = shap_values[2][0]
    else:
        sv = shap_values[0]

    LABELS = {
        "attendance_pct":    "Attendance Percentage",
        "ia1":               "IA-I Score",
        "ia2":               "IA-II Score",
        "ia3":               "IA-III Score",
        "assignment_rate":   "Assignment Submission Rate",
        "ia_trend":          "Assessment Score Trend",
        "att_trend":         "Attendance Trend",
        "submission_trend":  "Submission Trend",
    }

    factors = []
    for i, feat in enumerate(FEATURES):
        factors.append({
            "factor":    LABELS.get(feat, feat),
            "raw_name":  feat,
            "value":     round(float(sv[i]), 4),
            "direction": "positive" if sv[i] > 0 else "negative"
        })

    factors.sort(key=lambda x: abs(x["value"]), reverse=True)
    top3 = factors[:3]

    # Human-readable sentence
    parts = []
    if att < 65:    parts.append(f"attendance dropped to {att:.0f}% ({65 - att:.0f}% below safe threshold)")
    if ia2 < 50:    parts.append(f"IA-II score is low at {ia2:.0f}/100")
    if asgn < 60:   parts.append(f"assignment rate is only {asgn:.0f}%")
    if ia_trend < -5: parts.append(f"scores are declining (trend: {ia_trend:.1f})")

    if parts:
        sentence = "⚠️ Student is at risk because " + ", ".join(parts) + "."
    else:
        sentence = "✅ Student is performing within safe academic parameters."

    return top3, sentence
