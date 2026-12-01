# 🚇 Delhi Metro Crowd Predictor

A simple end-to-end machine learning web app that predicts whether a Delhi Metro station will be **Low**, **Medium**, or **High** crowded, based on trip context (station, line, day type, season, weather).

The project demonstrates four academic disciplines in one clean, working system:

| Discipline | What it delivers |
|---|---|
| **Machine Learning** | XGBoost classifier trained on Delhi Metro ridership data |
| **Probability & Statistics** | Class priors, descriptive statistics, Chi-square test of independence |
| **Data Visualization** | 5 static analytical charts + 2 live interactive charts |
| **Software Engineering** | Flask REST API + HTML/CSS/JS frontend + modular file structure |

---

## 📸 What You Get

- 🎯 **Prediction UI** — pick 5 attributes, get a color-coded crowd level with confidence bars
- 📊 **5 static charts** auto-generated into `reports/` for the report
- 🔬 **Statistical tests** printed to terminal (class priors, chi-square)
- 🚀 **One-click launcher** — double-click `start.bat`, browser opens automatically
- 🎨 **Modern dark UI** — gradient cards, animated bars, connection status pill

---

## 📁 Project Structure
delhi-metro-crowd-predictor/
│
├── start.bat ← double-click to launch everything
├── stop.bat ← (optional) kill any process on port 5000
├── README.md ← this file
├── requirements.txt ← Python dependencies
│
├── train_model.py ← ML + P&S: trains model, prints stats
├── visualize.py ← DV: generates 5 charts into reports/
├── app.py ← SE: Flask API + static file server
│
├── frontend/ ← UI (pure HTML/CSS/JS + Chart-free SVG bars)
│ ├── index.html
│ ├── style.css
│ └── script.js
│
├── data/
│ ├── delhi_metro_ridership_dataset_v2.csv ← download this
│ └── cleaned.csv ← auto-generated
│
├── reports/ ← auto-generated DV charts
│ ├── 01_class_distribution.png
│ ├── 02_station_heatmap.png
│ ├── 03_weather_vs_crowd.png
│ ├── 04_season_vs_crowd.png
│ └── 05_feature_importance.png
│
└── delhi_metro_crowd_model.pkl ← auto-generated trained model
