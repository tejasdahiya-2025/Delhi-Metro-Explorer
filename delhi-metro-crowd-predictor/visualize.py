"""
Data Visualization module — generates 5 charts from cleaned.csv.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import joblib

CLEANED    = "data/cleaned.csv"
MODEL_PATH = "delhi_metro_crowd_model.pkl"
OUT_DIR    = "reports"
TARGET     = "Crowd_Level"

os.makedirs(OUT_DIR, exist_ok=True)
sns.set_theme(style="darkgrid")

df = pd.read_csv(CLEANED)
print(f"✅ {len(df)} rows loaded from {CLEANED}")

def save(fig, name):
    path = os.path.join(OUT_DIR, name)
    fig.tight_layout(); fig.savefig(path, dpi=140); plt.close(fig)
    print(f"  📈 {path}")

order   = ["Low", "Medium", "High"]
palette = {"Low": "#22c55e", "Medium": "#f59e0b", "High": "#ef4444"}

# 1. Class distribution
fig, ax = plt.subplots(figsize=(7, 4))
sns.countplot(data=df, x=TARGET, order=order, palette=palette, ax=ax)
ax.set_title("Crowd Level Distribution")
save(fig, "01_class_distribution.png")

# 2. Station × Season heatmap
pivot = df.pivot_table(index="Station", columns="Season",
                       values=TARGET, aggfunc="count").fillna(0)
fig, ax = plt.subplots(figsize=(10, 6))
sns.heatmap(pivot, cmap="magma", ax=ax, cbar_kws={"label": "Ridership"})
ax.set_title("Ridership Heatmap (Station × Season)")
save(fig, "02_station_heatmap.png")

# 3. Weather vs Crowd
fig, ax = plt.subplots(figsize=(9, 4))
sns.countplot(data=df, x="Weather", hue=TARGET, hue_order=order, ax=ax)
ax.set_title("Crowd Level by Weather")
plt.xticks(rotation=30, ha="right")
save(fig, "03_weather_vs_crowd.png")

# 4. Season vs Crowd
fig, ax = plt.subplots(figsize=(8, 4))
sns.countplot(data=df, x="Season", hue=TARGET, hue_order=order, ax=ax)
ax.set_title("Crowd Level by Season")
save(fig, "04_season_vs_crowd.png")

# 5. Feature importance
art = joblib.load(MODEL_PATH)
fig, ax = plt.subplots(figsize=(7, 4))
sns.barplot(x=art["model"].feature_importances_, y=art["features"], ax=ax)
ax.set_title("Feature Importance (XGBoost)")
save(fig, "05_feature_importance.png")

print("\n✅ All 5 charts generated in reports/")