import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import xgboost as xgb
import joblib

# 1. Load features
features = pd.read_csv("data/elliptic_txs_features.csv", header=None)
features.rename(columns={0: "txId"}, inplace=True)

# 2. Load classes
classes = pd.read_csv("data/elliptic_txs_classes.csv")

# 3. Merge on txId
df = pd.merge(features, classes, on="txId")

# 4. Remove unknown labels
df = df[df["class"].isin(["1", "2"])]

# 5. Split features & labels
X = df.drop(columns=["txId", "class"])
y = df["class"].map({"1": 0, "2": 1})  # 0=licit, 1=illicit

# 6. Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 7. Train XGBoost
model = xgb.XGBClassifier(
    objective="binary:logistic",
    eval_metric="logloss",
    use_label_encoder=False,
    n_estimators=200,
    max_depth=8,
    learning_rate=0.1,
    subsample=0.8,
    colsample_bytree=0.8
)

model.fit(X_train, y_train)

# 8. Evaluate
y_pred = model.predict(X_test)
print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# 9. Save model
joblib.dump(model, "fraud_model.pkl")
print("✅ Model saved as fraud_model.pkl")
