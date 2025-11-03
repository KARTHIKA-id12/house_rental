import joblib
import pandas as pd
import numpy as np
import os

# --- Load model and scaler ---
model = joblib.load('house_rent_model.pkl')
scaler = joblib.load('scaler.pkl')
print("✅ Model and Scaler Loaded Successfully!\n")

# --- Reload dataset to get exact feature columns ---
path = "/root/.cache/kagglehub/datasets/iamsouravbanerjee/house-rent-prediction-dataset/versions/9"
csv_files = [f for f in os.listdir(path) if f.endswith('.csv')]
csv_path = os.path.join(path, csv_files[0])
df = pd.read_csv(csv_path)

# Drop missing values and encode categorical features (same as training)
from sklearn.preprocessing import LabelEncoder
df = df.dropna()
label_enc = LabelEncoder()
for col in df.select_dtypes(include=['object']).columns:
    df[col] = label_enc.fit_transform(df[col])

# Split into features and target
X = df.drop(columns=['Rent'])
y = df['Rent']

# --- Now get the exact feature names in order ---
feature_names = X.columns.tolist()
print("📋 Feature order used during training:\n", feature_names, "\n")

# --- Create a sample input with correct order ---
# Just fill in realistic numeric values for testing
# Make sure the number of features matches
sample_values = np.array([X.iloc[0].values])  # reuse 1 row from dataset for testing

# --- Convert to DataFrame with correct columns ---
sample_df = pd.DataFrame(sample_values, columns=feature_names)

# --- Scale and predict ---
scaled_data = scaler.transform(sample_df)
predicted_rent = model.predict(scaled_data)[0]

print(f"💰 Predicted Monthly Rent: ₹{predicted_rent:.2f}")
