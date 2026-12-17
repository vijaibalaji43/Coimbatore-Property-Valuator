import os
import json
import joblib
import onnx
from onnxmltools import convert_xgboost
from onnxmltools.convert.common.data_types import FloatTensorType

def export_assets():
    model_path = "models/coimbatore_valuation_model.pkl"
    output_dir = "mobile_assets"
    os.makedirs(output_dir, exist_ok=True)

    # Load Python trained artifact
    artifact = joblib.load(model_path)
    locality_rates = artifact["locality_type_rates"]
    xgb_model = artifact["pipeline"].named_steps["regressor"]

    # 1. Export Locality Lookup Table to JSON
    lookup_table = {
        f"{loc}|{ptype}": float(rate)
        for (loc, ptype), rate in locality_rates.items()
    }
    with open(os.path.join(output_dir, "locality_rates.json"), "w") as f:
        json.dump(lookup_table, f, indent=2)

    # 2. Get exact feature count from trained model (e.g., 302/303)
    num_features = xgb_model.n_features_in_

    # Export XGBoost model to ONNX with correct input dimensions
    initial_type = [("float_input", FloatTensorType([None, num_features]))]
    onnx_model = convert_xgboost(xgb_model, initial_types=initial_type)

    onnx_file_path = os.path.join(output_dir, "coimbatore_model.onnx")
    onnx.save_model(onnx_model, onnx_file_path)

    print(f"Successfully re-exported ONNX model with {num_features} input features!")

if __name__ == "__main__":
    export_assets()