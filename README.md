# House Rental App (Complete)

This is a complete Flask-based house rental application skeleton with:
- Role-based authentication (Admin/Owner/Tenant)
- Property CRUD with admin approval
- Booking system (tenant requests, owner approves/rejects)
- AI rent prediction placeholder (ml_models/model.py)
- SQLite database (auto-created)
- Modular routes (Blueprints)
- Basic templates (Bootstrap)

## Run Locally
1. Create venv: `python -m venv venv && source venv/bin/activate`
2. Install requirements: `pip install -r backend/requirements.txt`
3. Run: `python backend/app.py`
4. Open: http://127.0.0.1:5000

## Place your trained model
After training your model (as earlier), place:
- `house_rent_model.pkl`
- `scaler.pkl`
inside `backend/ml_models/` and modify `model.py` to load them.

Example output from training (for reference):

Path to dataset files: /root/.cache/kagglehub/datasets/iamsouravbanerjee/house-rent-prediction-dataset/versions/9
✅ Dataset Loaded Successfully!
Shape: (4746, 12)
... (truncated)
✅ Model and Scaler saved successfully!

