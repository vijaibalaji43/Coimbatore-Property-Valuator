# Coimbatore Property Valuator

An offline-capable mobile application and ML pipeline that evaluates real estate sale and rental prices in Coimbatore in real time, cross-checking seller quotes against predicted market values with valuation reasoning and appreciation forecasts.

## Mobile App Screenshots

| 1. Locality & Micro-Market | 2. Property Specs & Area | 3. Soil, Frontage & Price |
| :---: | :---: | :---: |
| <img src="ui_1_.jpeg" width="230" alt="Locality Selection"> | <img src="ui_2_.jpeg" width="230" alt="Property Specifications"> | <img src="ui_3_.jpeg" width="230" alt="Soil and Seller Asking Price"> |

| 4. Fair Market Verdict | 5. Pros, Cons & Transit Hubs | 6. Future CAGR Forecast |
| :---: | :---: | :---: |
| <img src="ui_4_.jpeg" width="230" alt="Valuation Verdict"> | <img src="ui_5_.jpeg" width="230" alt="Pros Cons and Connectivity"> | <img src="ui_6_.jpeg" width="230" alt="Future Appreciation Forecast"> |

## Project Components

### Machine Learning Pipeline & FastAPI Backend
- **`scraper.py`**: Collects local real estate property listings and locality attributes across Coimbatore.
- **`data_cleaner.py`**: Cleans, normalizes, and engineers features from raw property datasets (`coimbatore_raw.csv` -> `coimbatore_cleaned.csv`, `coimbatore_localities.json`).
- **`train_model.py`**: Trains ensemble gradient boosting models (**XGBoost**, **LightGBM**, **CatBoost**) for property sale valuation and rental estimation, saving artifacts (`coimbatore_sale_model.pkl`, `coimbatore_rent_model.pkl`, `coimbatore_valuation_model.pkl`) and evaluation metrics (`model_metrics.json`).
- **`export_mobile_engine.py` & `export_mobile_assets.py`**: Compiles trained model parameters and locality rate tables into lightweight JSON assets (`coimbatore_engine_data.json`, `locality_rates.json`) for offline mobile inference.
- **`main.py` & `routers.py`**: FastAPI backend endpoints for serving real-time predictions and valuation insights.

### Offline Cross-Platform Mobile App (Flutter)
- **`main.dart`**: Flutter mobile interface for entering property details and viewing real-time price cross-checks, pros/cons, connectivity context, and appreciation forecasts.
- **`valuation_engine.dart`**: On-device inference engine powered by **`coimbatore_model.onnx`**, `coimbatore_engine_data.json`, and `locality_rates.json` so predictions run **100% offline**.
- **`pubspec.yaml` & `pubspec.lock`**: Flutter package dependencies and configuration.

## Tech Stack
- **Machine Learning:** XGBoost, LightGBM, CatBoost, ONNX Runtime, Scikit-learn
- **Backend & API:** Python, FastAPI
- **Mobile Frontend:** Flutter, Dart

## Publication
- Research based on this architecture was published in the **International Journal of Scientific Research in Science, Engineering and Technology (IJSRSET)**.

## Setup & Installation
1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd Coimbatore-Property-Valuator
   ```
2. **Run the ML Pipeline & FastAPI Server:**
   ```bash
   pip install fastapi uvicorn xgboost lightgbm catboost scikit-learn pandas numpy
   python train_model.py
   uvicorn main:app --reload
   ```
3. **Run the Flutter Mobile App:**
   ```bash
   flutter pub get
   flutter run
   ```
