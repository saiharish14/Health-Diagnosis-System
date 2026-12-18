import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os
from datetime import datetime

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'health_diagnosis_model.pkl')

class HealthDiagnosisModel:
    """Machine Learning model for health diagnosis prediction"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = None
        self.disease_mapping = {
            0: "Common Cold",
            1: "Flu",
            2: "Heart Disease",
            3: "Diabetes",
            4: "Hypertension",
            5: "Respiratory Infection",
            6: "Gastroenteritis",
            7: "Migraine",
            8: "Anxiety",
            9: "Healthy"
        }
        self.severity_mapping = {
            "Common Cold": "Low",
            "Flu": "Medium", 
            "Heart Disease": "High",
            "Diabetes": "High",
            "Hypertension": "High",
            "Respiratory Infection": "Medium",
            "Gastroenteritis": "Medium",
            "Migraine": "Low",
            "Anxiety": "Low",
            "Healthy": "Low"
        }
    
    def generate_synthetic_data(self, n_samples=1000):
        """Generate synthetic medical data for training"""
        np.random.seed(42)
        
        data = []
        
        for _ in range(n_samples):
            # Generate age (18-80)
            age = np.random.randint(18, 81)
            
            # Generate vitals based on age and health conditions
            base_bp = 120 + (age - 30) * 0.5  # BP increases with age
            base_sugar = 90 + (age - 30) * 0.3
            base_cholesterol = 180 + (age - 30) * 0.8
            
            # Add some randomness
            bp = max(90, min(200, base_bp + np.random.normal(0, 15)))
            sugar = max(70, min(300, base_sugar + np.random.normal(0, 20)))
            cholesterol = max(120, min(350, base_cholesterol + np.random.normal(0, 25)))
            
            # Generate symptoms based on conditions
            fever = np.random.choice([0, 1], p=[0.7, 0.3])
            cough = np.random.choice([0, 1], p=[0.6, 0.4])
            fatigue = np.random.choice([0, 1], p=[0.5, 0.5])
            nausea = np.random.choice([0, 1], p=[0.8, 0.2])
            headache = np.random.choice([0, 1], p=[0.6, 0.4])
            breath = np.random.choice([0, 1], p=[0.8, 0.2])
            
            # Determine disease based on symptoms and vitals
            disease = self._determine_disease(age, bp, sugar, cholesterol, 
                                            fever, cough, fatigue, nausea, headache, breath)
            
            data.append({
                'age': age,
                'bp': int(bp),
                'sugar': int(sugar),
                'cholesterol': int(cholesterol),
                'fever': fever,
                'cough': cough,
                'fatigue': fatigue,
                'nausea': nausea,
                'headache': headache,
                'breath': breath,
                'disease': disease
            })
        
        return pd.DataFrame(data)
    
    def _determine_disease(self, age, bp, sugar, cholesterol, fever, cough, fatigue, nausea, headache, breath):
        """Determine disease based on symptoms and vitals"""
        
        # Heart Disease conditions
        if (bp > 140 or cholesterol > 240) and (fatigue or breath):
            return 2  # Heart Disease
        
        # Diabetes conditions
        if sugar > 140 and (fatigue or nausea):
            return 3  # Diabetes
        
        # Hypertension
        if bp > 150 and age > 40:
            return 4  # Hypertension
        
        # Respiratory Infection
        if cough and fever and breath:
            return 5  # Respiratory Infection
        
        # Gastroenteritis
        if nausea and fatigue and not fever:
            return 6  # Gastroenteritis
        
        # Migraine
        if headache and not fever and not cough:
            return 7  # Migraine
        
        # Anxiety
        if fatigue and headache and not fever and not cough:
            return 8  # Anxiety
        
        # Flu
        if fever and cough and fatigue:
            return 1  # Flu
        
        # Common Cold
        if cough and not fever:
            return 0  # Common Cold
        
        # Healthy
        return 9  # Healthy
    
    def train_model(self):
        """Train the machine learning model"""
        print("Generating synthetic training data...")
        df = self.generate_synthetic_data(1000)
        
        # Prepare features and target
        feature_columns = ['age', 'bp', 'sugar', 'cholesterol', 'fever', 'cough', 
                          'fatigue', 'nausea', 'headache', 'breath']
        
        X = df[feature_columns]
        y = df['disease']
        
        self.feature_names = feature_columns
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model = RandomForestClassifier(
            n_estimators=200,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42
        )
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"Model trained successfully!")
        print(f"Accuracy: {accuracy:.3f}")
        print("\nClassification Report:")
        labels = self.model.classes_
        print(classification_report(
            y_test, y_pred, labels=labels, zero_division=0,
            target_names=[self.disease_mapping[label] for label in labels]
        ))
        
        return accuracy
    
    def predict(self, patient_data):
        """Make prediction for patient data"""
        if self.model is None:
            raise ValueError("Model not trained. Call train_model() first.")
        
        # Convert to DataFrame
        df_input = pd.DataFrame([patient_data])
        
        # Ensure all required features are present
        for feature in self.feature_names:
            if feature not in df_input.columns:
                raise ValueError(f"Missing feature: {feature}")
        
        # Reorder columns to match training data
        df_input = df_input[self.feature_names]
        
        # Scale features
        X_scaled = self.scaler.transform(df_input)
        
        # Make prediction
        prediction = self.model.predict(X_scaled)[0]
        probabilities = self.model.predict_proba(X_scaled)[0]
        confidence = max(probabilities)
        
        disease_name = self.disease_mapping[prediction]
        severity = self.severity_mapping[disease_name]
        
        return {
            'predicted_disease': disease_name,
            'disease_code': prediction,
            'confidence_score': float(confidence),
            'severity_level': severity,
            'all_probabilities': {
                self.disease_mapping[label]: float(prob)
                for label, prob in zip(self.model.classes_, probabilities)
            }
        }
    
    def save_model(self, filepath=MODEL_PATH):
        """Save trained model to file"""
        if self.model is None:
            raise ValueError("No model to save. Train model first.")
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'disease_mapping': self.disease_mapping,
            'severity_mapping': self.severity_mapping,
            'trained_at': datetime.now().isoformat()
        }
        
        joblib.dump(model_data, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath=MODEL_PATH):
        """Load trained model from file"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        model_data = joblib.load(filepath)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.disease_mapping = model_data['disease_mapping']
        self.severity_mapping = model_data['severity_mapping']
        
        print(f"Model loaded from {filepath}")
        print(f"Model trained at: {model_data.get('trained_at', 'Unknown')}")
    
    def get_model_info(self):
        """Get information about the current model"""
        if self.model is None:
            return {"status": "No model loaded"}
        
        return {
            "status": "Model loaded",
            "feature_count": len(self.feature_names) if self.feature_names else 0,
            "disease_categories": len(self.model.classes_),
            "model_type": type(self.model).__name__,
            "feature_names": self.feature_names,
            "disease_mapping": self.disease_mapping
        }

# Global model instance
diagnosis_model = HealthDiagnosisModel()


