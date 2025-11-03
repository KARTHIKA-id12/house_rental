# ml_models/model.py - Loads saved model if available; falls back to heuristic.
import os
import math
import json

_MODEL = None
_SCALER = None
# Feature order used during training (from test.py output)
FEATURE_ORDER = [
    'Posted On',
    'BHK',
    'Size',
    'Floor',
    'Area Type',
    'Area Locality',
    'City',
    'Furnishing Status',
    'Tenant Preferred',
    'Bathroom',
    'Point of Contact',
]

def _load_artifacts():
    global _MODEL, _SCALER
    if _MODEL is not None:
        return
    try:
        import joblib
        base_dir = os.path.dirname(__file__)
        model_path = os.path.join(base_dir, 'house_rent_model.pkl')
        scaler_path = os.path.join(base_dir, 'scaler.pkl')
        enc_path = os.path.join(base_dir, 'encodings.json')
        if os.path.exists(model_path):
            _MODEL = joblib.load(model_path)
        else:
            raise FileNotFoundError('house_rent_model.pkl not found in ml_models')
        if os.path.exists(scaler_path):
            _SCALER = joblib.load(scaler_path)
    except Exception:
        _MODEL = None
        _SCALER = None
        raise

def _heuristic(area, rooms):
    try:
        area_val = float(area) if area else 500.0
    except Exception:
        area_val = 500.0
    try:
        rooms_val = float(rooms) if rooms else 2.0
    except Exception:
        rooms_val = 2.0
    base = 5000.0
    score = base + (area_val * 10.0) + (rooms_val * 2000.0)
    return max(3000, int(score))

def predict_price(area, city=None, rooms=2, bathrooms=1, furnishing='Unfurnished', location=None, tenant_type=None, area_type=None, floor=None, point_of_contact=None, posted_on=None):
    """Return dict with predicted_rent string and status.
    Inputs are strings/numbers from form. Uses saved model if present.
    """
    _load_artifacts()
    # Enforce using the trained model only
    if _MODEL is None:
        raise RuntimeError('Model is not loaded')

    # Attempt a lightweight, robust prediction using whatever columns the model expects.
    try:
        import pandas as pd
        # Build exact 11-feature numeric vector expected by training
        # We do not re-label encode categories here; we use safe numeric mocks
        # matching test.py flow (scaler -> model)
        # Load optional encodings mapping if provided
        base_dir = os.path.dirname(__file__)
        enc_path = os.path.join(base_dir, 'encodings.json')
        encodings = {}
        try:
            with open(enc_path, 'r', encoding='utf-8') as f:
                encodings = json.load(f)
        except Exception:
            encodings = {}

        def enc(col, val, fallback=0.0):
            try:
                mapping = encodings.get(col) or {}
                if val is None or val == '':
                    return float(fallback)
                # normalize key lookup
                key = str(val).strip()
                return float(mapping.get(key, fallback))
            except Exception:
                return float(fallback)

        defaults = {
            'Posted On': 0.0,            # label-encoded date
            'BHK': float(int(rooms) if rooms else 2),
            'Size': float(area) if area else 850.0,
            'Floor': enc('Floor', floor, 0.0),
            'Area Type': enc('Area Type', area_type, 0.0),
            'Area Locality': enc('Area Locality', location, 0.0),
            'City': enc('City', city, 0.0),
            'Furnishing Status': enc('Furnishing Status', furnishing, 0.0),
            'Tenant Preferred': enc('Tenant Preferred', tenant_type, 0.0),
            'Bathroom': float(int(bathrooms) if bathrooms else 1),
            'Point of Contact': enc('Point of Contact', point_of_contact, 0.0),
        }
        # Arrange in strict order and numeric dtype
        row = [float(defaults[name]) for name in FEATURE_ORDER]
        df = pd.DataFrame([row], columns=FEATURE_ORDER)
        # Use scaler if available like in test.py
        X = _SCALER.transform(df) if _SCALER is not None else df
        y_pred = _MODEL.predict(X)
        pred_val = y_pred[0]
        if isinstance(pred_val, (list, tuple)):
            pred_val = pred_val[0]
        pred_val = int(max(3000, float(pred_val)))
        return {'predicted_rent': f'₹{pred_val}', 'status': 'model'}
    except Exception as e:
        # Surface a clear error so the UI can show a message
        raise RuntimeError(f'Model prediction failed: {e}')
