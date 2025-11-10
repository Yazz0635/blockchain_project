import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import xgboost as xgb
import joblib

# 1. Load your FINAL combined and cleaned dataset
try:
    df = pd.read_csv("final_training_data.csv")
except FileNotFoundError:
    print("Error: 'final_training_data.csv' not found. Make sure the merge script ran successfully.")
    exit()

print("✅ Final dataset loaded successfully.")

# --- Data Cleaning and Validation ---
df.replace([np.inf, -np.inf], np.nan, inplace=True)
df.dropna(inplace=True)
value_cap = df['value_ether'].quantile(0.999)
fee_cap = df['fee_ether'].quantile(0.999)
df = df[df['value_ether'] < value_cap]
df = df[df['fee_ether'] < fee_cap]

print("Final dataset shape after cleaning:", df.shape)
print("Class distribution:\n", df['class'].value_counts())

# 2. Select features and the target label
# --- THIS IS THE CRITICAL CHANGE ---
features_to_use = ['value_ether', 'fee_ether'] # We have REMOVED 'blockNum'
X = df[features_to_use]
y = df['class']

print(f"\nUsing REALISTIC features: {features_to_use}")

# 3. Split the data for training and testing
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)

# 4. Train the final XGBoost model
print("\n🚀 Training REALISTIC XGBoost model...")
model = xgb.XGBClassifier(
    objective="binary:logistic",
    eval_metric="logloss",
    n_estimators=100,
    max_depth=6,
    learning_rate=0.1
)

model.fit(X_train, y_train)
print("✅ Realistic model training complete.")

# 5. Evaluate the new model
print("\n--- REALISTIC Model Evaluation ---")
y_pred = model.predict(X_test)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Licit (Class 0)', 'Illicit (Class 1)']))

# 6. Save the final, realistic model
joblib.dump(model, "realistic_fraud_model.pkl")
print("\n✅ Realistic model saved as 'realistic_fraud_model.pkl'")