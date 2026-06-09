# train_model.py
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

# ----------------- Dummy Dataset ----------------- #
data = {
    "age": [25, 50, 30, 45, 60],
    "bp": [120, 140, 130, 150, 135],
    "sugar": [90, 150, 100, 160, 110],
    "cholesterol": [180, 220, 200, 240, 210],
    "fever": [1, 1, 0, 0, 1],
    "cough": [1, 0, 1, 0, 1],
    "fatigue": [1, 0, 1, 0, 1],
    "nausea": [0, 1, 0, 1, 1],
    "headache": [0, 1, 1, 0, 1],
    "breath": [0, 1, 0, 1, 1],
    "disease": ["Flu", "Heart Disease", "Cold", "Heart Disease", "Flu"]
}

df = pd.DataFrame(data)

# Features and labels
X = df[["age","bp","sugar","cholesterol","fever","cough","fatigue","nausea","headache","breath"]]
y = df["disease"]

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model in memory
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# ----------------- Optional: Test prediction -----------------
sample_input = pd.DataFrame([{
    "age": 40,
    "bp": 130,
    "sugar": 120,
    "cholesterol": 200,
    "fever": 1,
    "cough": 0,
    "fatigue": 1,
    "nausea": 0,
    "headache": 1,
    "breath": 0
}])

prediction = model.predict(sample_input)[0]
print("Predicted disease for sample input:", prediction)

# Note: No model.pkl is generated
