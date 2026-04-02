# phase2_modeling.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Machine learning
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, mean_squared_error, mean_absolute_error, r2_score
from sklearn.ensemble import RandomForestRegressor

# Model persistence
import joblib

# Load the master dataset
df = pd.read_csv("data/processed/master_telecom_ops.csv")

# Basic info
print("Shape:", df.shape)
print("\nfault_code distribution:")
print(df['fault_code'].value_counts())
print("\nFirst 5 rows:")
print(df.head())

# ============================================
# TASK 2: Feature Selection for XGBoost
# ============================================

# These are the telemetry metrics that indicate network health
features = ['latency_ms', 'packet_loss_pct', 'cpu_utilization_pct',
            'Signal Strength (dBm)', 'Download Speed (Mbps)',
            'Jitter (ms)', 'Handover Count']

target = 'fault_code'

X = df[features]
y = df[target]

print("\nFeatures shape:", X.shape)
print("Target shape:", y.shape)
print("\nFeature columns:", list(X.columns))

# ============================================
# TASK 3: Encode Labels & Train/Test Split
# ============================================

# Step 1: Convert fault_code strings → numbers
le = LabelEncoder()
y_encoded = le.fit_transform(y)

# See the mapping
print("\nLabel Mapping:")
for i, label in enumerate(le.classes_):
    print(f"  {label} → {i}")

# Step 2: Split into train (80%) and test (20%)
X_train, X_test, y_train, y_test = train_test_split(
    X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
)

print(f"\nTraining set: {X_train.shape[0]} rows")
print(f"Test set:     {X_test.shape[0]} rows")


# ============================================
# TASK 4: Train XGBoost Fault Classifier
# ============================================

# Handle class imbalance by calculating weights
from collections import Counter
class_counts = Counter(y_train)
total = len(y_train)
class_weights = {cls: total / count for cls, count in class_counts.items()}
sample_weights = np.array([class_weights[cls] for cls in y_train])

print("\nClass weights:")
for cls, weight in sorted(class_weights.items()):
    print(f"  Class {le.classes_[cls]} ({cls}): {weight:.2f}")

# Train XGBoost
xgb_model = xgb.XGBClassifier(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.1,
    random_state=42,
    eval_metric='mlogloss'
)

xgb_model.fit(X_train, y_train, sample_weight=sample_weights)
print("\n✅ XGBoost model trained successfully!")

# ============================================
# TASK 5: Evaluate XGBoost
# ============================================

# Predict on test set
y_pred = xgb_model.predict(X_test)

# Classification Report
print("\n📊 XGBoost Classification Report:")
print(classification_report(y_test, y_pred, target_names=le.classes_))

# Confusion Matrix Heatmap
cm = confusion_matrix(y_test, y_pred)
plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=le.classes_, yticklabels=le.classes_)
plt.title('XGBoost Fault Classification — Confusion Matrix')
plt.xlabel('Predicted')
plt.ylabel('Actual')
plt.tight_layout()
plt.savefig('assets/xgb_confusion_matrix.png', dpi=150)
plt.close()  # plt.show() blocks execution — use close() since we saved to file
print("✅ Confusion matrix saved as xgb_confusion_matrix.png")


# ============================================
# TASK 6: Train Random Forest TTR Predictor  
# ============================================

# Step 1: Filter — only fault rows with actual resolution time
fault_df = df[(df['fault_code'] != 'NORMAL') & (df['ttr_minutes'] > 0)].copy()
print(f"\n🔧 Fault rows for TTR model: {len(fault_df)}")

# Step 2: Prepare features
# Encode fault_code and priority as numbers
le_fault = LabelEncoder()
le_priority = LabelEncoder()
fault_df['fault_encoded'] = le_fault.fit_transform(fault_df['fault_code'])
fault_df['priority_encoded'] = le_priority.fit_transform(fault_df['priority'])

ttr_features = ['fault_encoded', 'priority_encoded', 'latency_ms',
                'packet_loss_pct', 'cpu_utilization_pct', 'Signal Strength (dBm)']

X_ttr = fault_df[ttr_features]
y_ttr = fault_df['ttr_minutes']

print(f"TTR Features shape: {X_ttr.shape}")
print(f"TTR Target stats:\n{y_ttr.describe()}")

# Step 3: Split
X_ttr_train, X_ttr_test, y_ttr_train, y_ttr_test = train_test_split(
    X_ttr, y_ttr, test_size=0.2, random_state=42
)

# Step 4: Train Random Forest
rf_model = RandomForestRegressor(
    n_estimators=200,
    max_depth=15,
    random_state=42,
    n_jobs=-1
)
rf_model.fit(X_ttr_train, y_ttr_train)
print("\n✅ Random Forest TTR model trained!")

# Step 5: Evaluate
y_ttr_pred = rf_model.predict(X_ttr_test)  
rmse = np.sqrt(mean_squared_error(y_ttr_test, y_ttr_pred))
mae = mean_absolute_error(y_ttr_test, y_ttr_pred)
r2 = r2_score(y_ttr_test, y_ttr_pred)

print(f"\n📊 TTR Model Evaluation:")
print(f"  RMSE:  {rmse:.2f} minutes")
print(f"  MAE:   {mae:.2f} minutes")
print(f"  R²:    {r2:.4f}")


# ============================================
# TASK 7: Save Models & Encoders
# ============================================

# Save XGBoost fault classifier
joblib.dump(xgb_model, 'models/xgb_fault_classifier.pkl')
print("\n💾 Saved: models/xgb_fault_classifier.pkl")

# Save Random Forest TTR predictor
joblib.dump(rf_model, 'models/rf_ttr_predictor.pkl')
print("💾 Saved: models/rf_ttr_predictor.pkl")

# Save encoders (needed to decode predictions later)
joblib.dump(le, 'models/fault_label_encoder.pkl')          # For XGBoost
joblib.dump(le_fault, 'models/ttr_fault_encoder.pkl')       # For TTR model
joblib.dump(le_priority, 'models/ttr_priority_encoder.pkl') # For TTR model
print("💾 Saved: models/fault_label_encoder.pkl, models/ttr_fault_encoder.pkl, models/ttr_priority_encoder.pkl")

print("\n🎉 PHASE 2 COMPLETE! All models saved.")
