import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import xgboost as xgb
import joblib

# 1. Load your newly created labeled dataset
try:
    df = pd.read_csv("labeled_ethereum_data.csv")
except FileNotFoundError:
    print("Error: 'labeled_ethereum_data.csv' not found. Make sure the collector script ran successfully.")
    exit()

print("✅ Dataset loaded successfully.")

# --- STEP 1: CLEANING ---
print("\n--- Cleaning Data ---")
# Replace infinite values with NaN (Not a Number)
df.replace([np.inf, -np.inf], np.nan, inplace=True)
# Drop rows with any missing values
df.dropna(inplace=True)
print(f"Dataset shape after dropping NaN: {df.shape}")

# --- STEP 2: REMOVING EXTREME OUTLIERS ---
# We calculate the 99.9th percentile for value and fee
# Any transaction above this is an extreme outlier
value_cap = df['value_ether'].quantile(0.999)
fee_cap = df['fee_ether'].quantile(0.999)

print(f"Removing transactions with value > {value_cap:.2f} ETH or fee > {fee_cap:.4f} ETH")

# Keep only the rows that are NOT outliers
original_rows = len(df)
df = df[df['value_ether'] < value_cap]
df = df[df['fee_ether'] < fee_cap]
print(f"Removed {original_rows - len(df)} extreme outlier rows.")
# --- End of New Steps ---


print("\nDataset shape after cleaning:", df.shape)
print("Class distribution:\n", df['class'].value_counts())

# 2. Select features (X) and the target label (y)
features_to_use = ['blockNum', 'value_ether', 'fee_ether']
X = df[features_to_use]
y = df['class']

print(f"\nUsing features: {features_to_use}")

# 3. Split the data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)

# 4. Train the XGBoost model
print("\n🚀 Training XGBoost model...")
model = xgb.XGBClassifier(
    objective="binary:logistic",
    eval_metric="logloss",
    use_label_encoder=False,
    n_estimators=100,
    max_depth=6,
    learning_rate=0.1
)

model.fit(X_train, y_train)
print("✅ Model training complete.")

# 5. Evaluate the new model on the test data
print("\n--- Model Evaluation ---")
y_pred = model.predict(X_test)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Licit (Class 0)', 'Illicit (Class 1)']))

# 6. Save your new, powerful model
joblib.dump(model, "ethereum_fraud_model.pkl")
print("\n✅ New model saved as 'ethereum_fraud_model.pkl'")