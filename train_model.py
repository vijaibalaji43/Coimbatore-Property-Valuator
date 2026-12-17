import os
import sys
import json
import joblib
import numpy as np
import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error, mean_absolute_percentage_error
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
from catboost import CatBoostRegressor


def train_coimbatore_ml_models(
    data_path: str = "data/processed/coimbatore_cleaned.csv",
    model_dir: str = "models",
):
    print("=================================================================")
    print(" COIMBATORE REAL ESTATE ML VALUATION PIPELINE")
    print(" Training XGBoost, LightGBM, and CatBoost on Real-World Data")
    print("=================================================================\n")

    df = pd.read_csv(data_path)
    os.makedirs(model_dir, exist_ok=True)

    results_summary = {}

    for tx_type in ["Sale", "Rent"]:
        sub_df = df[df["transaction_type"] == tx_type].copy() if tx_type == "Sale" else df[df["transaction_type"].isin(["Rent", "Lease"])].copy()
        print(f"\n>>> Training Tri-Model Pipeline for Transaction Type: [{tx_type.upper()}] ({len(sub_df)} listings)...")

        # 1. Leak-Free Train / Test Split (80/20)
        train_df, test_df = train_test_split(sub_df, test_size=0.20, random_state=42)

        # 2. Target Encoding for Locality & Property Type Medians strictly on Training Split
        loc_type_medians = (
            train_df.groupby(["locality", "property_type"])["price_per_sqft"]
            .median()
            .to_dict()
        )
        loc_medians = train_df.groupby("locality")["price_per_sqft"].median().to_dict()
        global_median = train_df["price_per_sqft"].median()

        def compute_median_rate(row):
            pair_key = (row["locality"], row["property_type"])
            if pair_key in loc_type_medians:
                return loc_type_medians[pair_key]
            if row["locality"] in loc_medians:
                return loc_medians[row["locality"]]
            return global_median

        train_df["locality_median_rate"] = train_df.apply(compute_median_rate, axis=1)
        test_df["locality_median_rate"] = test_df.apply(compute_median_rate, axis=1)

        train_df["log_area_sqft"] = np.log(train_df["area_sqft"])
        test_df["log_area_sqft"] = np.log(test_df["area_sqft"])

        feature_cols = [
            "log_area_sqft",
            "bhk",
            "locality_median_rate",
            "dist_airport_km",
            "dist_railway_km",
            "dist_gandhipuram_km",
            "dist_it_hub_km",
            "locality",
            "property_type",
            "soil_type",
        ]

        X_train = train_df[feature_cols]
        y_train = np.log1p(train_df["price_inr"])
        X_test = test_df[feature_cols]
        y_test = np.log1p(test_df["price_inr"])
        y_test_actual = np.expm1(y_test)

        cat_cols = ["locality", "property_type", "soil_type"]
        num_cols = [
            "log_area_sqft",
            "bhk",
            "locality_median_rate",
            "dist_airport_km",
            "dist_railway_km",
            "dist_gandhipuram_km",
            "dist_it_hub_km",
        ]

        preprocessor = ColumnTransformer(
            transformers=[
                ("num", StandardScaler(), num_cols),
                ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
            ]
        )

        X_train_proc = preprocessor.fit_transform(X_train)
        X_test_proc = preprocessor.transform(X_test)

        # -----------------------------------------------------------------
        # Model 1: XGBoost Regressor
        # -----------------------------------------------------------------
        print("  [1/3] Training XGBoost Regressor...")
        xgb_model = XGBRegressor(
            n_estimators=350,
            learning_rate=0.04,
            max_depth=5,
            subsample=0.85,
            colsample_bytree=0.85,
            reg_alpha=0.1,
            reg_lambda=1.0,
            random_state=42,
            n_jobs=-1,
        )
        xgb_model.fit(X_train_proc, y_train)
        xgb_preds_log = xgb_model.predict(X_test_proc)
        xgb_preds = np.expm1(xgb_preds_log)

        xgb_r2 = r2_score(y_test, xgb_preds_log)
        xgb_mae = mean_absolute_error(y_test_actual, xgb_preds)
        xgb_rmse = np.sqrt(mean_squared_error(y_test_actual, xgb_preds))
        xgb_mape = mean_absolute_percentage_error(y_test_actual, xgb_preds) * 100

        # -----------------------------------------------------------------
        # Model 2: LightGBM Regressor
        # -----------------------------------------------------------------
        print("  [2/3] Training LightGBM Regressor...")
        lgbm_model = LGBMRegressor(
            n_estimators=350,
            learning_rate=0.04,
            num_leaves=31,
            subsample=0.85,
            colsample_bytree=0.85,
            random_state=42,
            verbose=-1,
            n_jobs=-1,
        )
        lgbm_model.fit(X_train_proc, y_train)
        lgbm_preds_log = lgbm_model.predict(X_test_proc)
        lgbm_preds = np.expm1(lgbm_preds_log)

        lgbm_r2 = r2_score(y_test, lgbm_preds_log)
        lgbm_mae = mean_absolute_error(y_test_actual, lgbm_preds)
        lgbm_rmse = np.sqrt(mean_squared_error(y_test_actual, lgbm_preds))
        lgbm_mape = mean_absolute_percentage_error(y_test_actual, lgbm_preds) * 100

        # -----------------------------------------------------------------
        # Model 3: CatBoost Regressor
        # -----------------------------------------------------------------
        print("  [3/3] Training CatBoost Regressor...")
        cat_model = CatBoostRegressor(
            iterations=400,
            learning_rate=0.04,
            depth=6,
            random_seed=42,
            verbose=0,
        )
        cat_model.fit(X_train_proc, y_train)
        cat_preds_log = cat_model.predict(X_test_proc)
        cat_preds = np.expm1(cat_preds_log)

        cat_r2 = r2_score(y_test, cat_preds_log)
        cat_mae = mean_absolute_error(y_test_actual, cat_preds)
        cat_rmse = np.sqrt(mean_squared_error(y_test_actual, cat_preds))
        cat_mape = mean_absolute_percentage_error(y_test_actual, cat_preds) * 100

        # -----------------------------------------------------------------
        # Weighted Ensemble Blend (40% XGB + 35% LGBM + 25% CatBoost)
        # -----------------------------------------------------------------
        ens_preds_log = 0.40 * xgb_preds_log + 0.35 * lgbm_preds_log + 0.25 * cat_preds_log
        ens_preds = np.expm1(ens_preds_log)

        ens_r2 = r2_score(y_test, ens_preds_log)
        ens_mae = mean_absolute_error(y_test_actual, ens_preds)
        ens_rmse = np.sqrt(mean_squared_error(y_test_actual, ens_preds))
        ens_mape = mean_absolute_percentage_error(y_test_actual, ens_preds) * 100

        # Print Out-of-Sample Performance Table
        print("\n  ================================================================")
        print(f"  PERFORMANCE BENCHMARK (OUT-OF-SAMPLE TEST SET: {len(test_df)} samples)")
        print("  ================================================================")
        print(f"  {'Model':<16} | {'R2 Score':<10} | {'MAE (Rs)':<14} | {'RMSE (Rs)':<14} | {'MAPE (%)':<8}")
        print("  ----------------------------------------------------------------")
        print(f"  {'XGBoost':<16} | {xgb_r2:<10.4f} | Rs.{xgb_mae:<11,.2f} | Rs.{xgb_rmse:<11,.2f} | {xgb_mape:<7.2f}%")
        print(f"  {'LightGBM':<16} | {lgbm_r2:<10.4f} | Rs.{lgbm_mae:<11,.2f} | Rs.{lgbm_rmse:<11,.2f} | {lgbm_mape:<7.2f}%")
        print(f"  {'CatBoost':<16} | {cat_r2:<10.4f} | Rs.{cat_mae:<11,.2f} | Rs.{cat_rmse:<11,.2f} | {cat_mape:<7.2f}%")
        print(f"  {'Ensemble (Blend)':<16} | {ens_r2:<10.4f} | Rs.{ens_mae:<11,.2f} | Rs.{ens_rmse:<11,.2f} | {ens_mape:<7.2f}%")
        print("  ================================================================\n")

        results_summary[tx_type] = {
            "xgboost": {"r2": xgb_r2, "mae": xgb_mae, "rmse": xgb_rmse, "mape": xgb_mape},
            "lightgbm": {"r2": lgbm_r2, "mae": lgbm_mae, "rmse": lgbm_rmse, "mape": lgbm_mape},
            "catboost": {"r2": cat_r2, "mae": cat_mae, "rmse": cat_rmse, "mape": cat_mape},
            "ensemble": {"r2": ens_r2, "mae": ens_mae, "rmse": ens_rmse, "mape": ens_mape},
        }

        # Save model artifact
        artifact_path = os.path.join(model_dir, f"coimbatore_{tx_type.lower()}_model.pkl")
        joblib.dump(
            {
                "preprocessor": preprocessor,
                "xgb_model": xgb_model,
                "lgbm_model": lgbm_model,
                "cat_model": cat_model,
                "loc_type_medians": loc_type_medians,
                "loc_medians": loc_medians,
                "global_median": global_median,
                "feature_cols": feature_cols,
                "metrics": results_summary[tx_type],
            },
            artifact_path,
        )
        print(f"  Saved {tx_type} model artifact -> {artifact_path}")

    # Save benchmark metrics to JSON
    with open(os.path.join(model_dir, "model_metrics.json"), "w") as f:
        json.dump(results_summary, f, indent=2)

    print("\nAll models trained and saved successfully!")
    return results_summary


if __name__ == "__main__":
    train_coimbatore_ml_models()