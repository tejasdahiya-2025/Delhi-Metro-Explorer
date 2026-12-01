"""
ML + P&S module (v3) — adapted to the actual Kaggle dataset schema.
Derives Crowd_Level from Total_Footfall tertiles.
"""
import pandas as pd
import joblib
from scipy.stats import chi2_contingency
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
from xgboost import XGBClassifier

DATA_PATH  = "data/delhi_metro_ridership_dataset_v2.csv"
CLEANED    = "data/cleaned.csv"
MODEL_PATH = "delhi_metro_crowd_model.pkl"

# ---------- Load ----------
df = pd.read_csv(DATA_PATH)
print(f"✅ Loaded {len(df)} rows × {len(df.columns)} columns")

# ---------- Feature engineering ----------
# Target: bucket Total_Footfall into tertiles
q1, q2 = df["Total_Footfall"].quantile([1 / 3, 2 / 3])
df["Crowd_Level"] = pd.cut(
    df["Total_Footfall"],
    bins=[-float("inf"), q1, q2, float("inf")],
    labels=["Low", "Medium", "High"],
)
print(f"✅ Crowd_Level derived from Total_Footfall "
      f"(Low < {q1:.0f} ≤ Medium < {q2:.0f} ≤ High)")

# Day_Type from Is_Weekend
df["Day_Type"] = df["Is_Weekend"].map({0: "Weekday", 1: "Weekend"})
df["Day_Type"] = df["Day_Type"].fillna("Weekday")

# Rename to canonical feature names
df = df.rename(columns={
    "Station_Name":      "Station",
    "Weather_Condition": "Weather",
})

FEATURES = ["Station", "Line", "Day_Type", "Season", "Weather"]
TARGET   = "Crowd_Level"

# ---------- Clean ----------
df = df.dropna(subset=FEATURES + [TARGET])
print(f"✅ {len(df)} valid rows after cleaning\n")

# ---------- P&S: descriptive stats ----------
print("📊 DESCRIPTIVE STATISTICS")
print("-" * 40)
print("Class priors:")
print(df[TARGET].value_counts(normalize=True).round(4).to_string())
print(f"\nTotal_Footfall → mean={df['Total_Footfall'].mean():.0f}, "
      f"std={df['Total_Footfall'].std():.0f}")

# ---------- P&S: Chi-square ----------
print("\n📊 CHI-SQUARE (Station × Crowd_Level)")
print("-" * 40)
table = pd.crosstab(df["Station"], df[TARGET])
chi2, p, dof, _ = chi2_contingency(table)
print(f"chi² = {chi2:.3f}, dof = {dof}, p-value = {p:.3g}")
print("→ Significant" if p < 0.05 else "→ Not significant at α=0.05")

# ---------- Encode ----------
encoders = {}
df_enc   = df.copy()
for col in FEATURES:
    le = LabelEncoder()
    df_enc[col] = le.fit_transform(df_enc[col].astype(str))
    encoders[col] = le

tgt_encoder = LabelEncoder()
y = tgt_encoder.fit_transform(df_enc[TARGET].astype(str))
X = df_enc[FEATURES]

# ---------- Split ----------
X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ---------- Train XGBoost ----------
model = XGBClassifier(
    n_estimators=200, max_depth=6, learning_rate=0.1,
    objective="multi:softprob", num_class=len(tgt_encoder.classes_),
    random_state=42, eval_metric="mlogloss",
)
model.fit(X_tr, y_tr)

# ---------- Evaluate ----------
y_pred = model.predict(X_te)
print(f"\n🎯 TEST ACCURACY = {accuracy_score(y_te, y_pred):.4f}\n")
print(classification_report(y_te, y_pred, target_names=tgt_encoder.classes_))

# ---------- Save ----------
joblib.dump({
    "model": model,
    "feature_encoders": encoders,
    "target_encoder": tgt_encoder,
    "features": FEATURES,
    "class_priors": df[TARGET].value_counts(normalize=True).round(4).to_dict(),
}, MODEL_PATH)
print(f"\n✅ Model saved → {MODEL_PATH}")

# ---------- Save cleaned data for visualize.py ----------
df.to_csv(CLEANED, index=False)
print(f"✅ Cleaned data → {CLEANED}")