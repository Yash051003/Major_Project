import numpy as np
import pandas as pd
import pickle
from tensorflow.keras.models import load_model
from django.conf import settings
import os

class FaultDetectionPredictor:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.class_names = ['Ideal', 'Circuit 1 Fault', 'Circuit 2 Fault', 'Circuit 3 Fault']
        self.load_model()
    
    def load_model(self):
        """Load the trained model and scaler"""
        try:
            self.model = load_model(settings.ML_MODEL_PATH)
            with open(settings.SCALER_PATH, 'rb') as f:
                self.scaler = pickle.load(f)
        except Exception as e:
            print(f"Error loading model: {e}")
            raise
    
    def preprocess_input(self, input_data):
        """
        Preprocess input data to match training format
        input_data: dict with keys matching form fields
        
        Expected: 27 features total
        - 8 base features (currents and power losses)
        - 19 additional features (depends on your training data structure)
        """
        # Create base features (8 features)
        features = [
            input_data['current_1'],
            input_data['p_l_1'],
            input_data['current_2'],
            input_data['p_l_2'],
            input_data['current_3'],
            input_data['p_l_3'],
            input_data['current_ideal'],
            input_data['p_l_ideal']
        ]
        
        # OPTION 1: If your model uses 19 one-hot encoded time slots (not 24)
        # This would give 8 + 19 = 27 features
        time_value = input_data['time_value']
        time_encoding = [0] * 19  # 19 time slots (for times 1-19)
        if 1 <= time_value <= 19:
            time_encoding[time_value - 1] = 1
        
        # OPTION 2: If your model uses calculated time features instead
        # Uncomment this section and comment out OPTION 1 above if needed
        # time_value = input_data['time_value']
        # time_features = [
        #     time_value,  # raw time value
        #     np.sin(2 * np.pi * time_value / 24),  # cyclical encoding
        #     np.cos(2 * np.pi * time_value / 24),
        #     # Add other engineered features to reach 19 total additional features
        # ]
        # all_features = features + time_features
        
        # OPTION 3: If model uses different time representation
        # Adjust based on your actual training data
        
        # Combine features (using OPTION 1)
        all_features = features + time_encoding
        
        # Convert to numpy array and reshape
        X = np.array(all_features).reshape(1, -1)
        
        # Debug: Print feature count
        print(f"Number of features created: {X.shape[1]}")
        print(f"Scaler expects: {self.scaler.n_features_in_} features")
        
        # Validate feature count
        if X.shape[1] != self.scaler.n_features_in_:
            raise ValueError(
                f"Feature mismatch! Created {X.shape[1]} features, "
                f"but scaler expects {self.scaler.n_features_in_} features"
            )
        
        # Scale the features
        X_scaled = self.scaler.transform(X)
        
        return X_scaled
    
    def predict(self, input_data):
        """
        Make prediction and return result with confidence
        """
        # Preprocess input
        X_scaled = self.preprocess_input(input_data)
        
        # Make prediction
        predictions = self.model.predict(X_scaled, verbose=0)
        
        # Get predicted class and confidence
        predicted_class = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class]) * 100
        
        # Get all class probabilities
        all_probabilities = {
            self.class_names[i]: float(predictions[0][i]) * 100 
            for i in range(len(self.class_names))
        }
        
        result = {
            'prediction': self.class_names[predicted_class],
            'confidence': confidence,
            'all_probabilities': all_probabilities,
            'raw_predictions': predictions[0].tolist()
        }
        
        return result
    
    def get_explanation(self, prediction_result, input_data):
        """
        Generate explanation for the prediction
        """
        prediction = prediction_result['prediction']
        confidence = prediction_result['confidence']
        
        explanations = {
            'Ideal': f"""
                The system detected an <strong>IDEAL</strong> operating condition with {confidence:.2f}% confidence.
                
                <strong>Analysis:</strong>
                <ul>
                    <li>All three circuits are operating within normal parameters</li>
                    <li>Current values are balanced across circuits</li>
                    <li>Power losses are within expected ranges</li>
                    <li>No fault detected in the microgrid system</li>
                </ul>
                
                <strong>Recommendation:</strong> Continue normal operation. Regular monitoring recommended.
            """,
            'Circuit 1 Fault': f"""
                The system detected a <strong>FAULT IN CIRCUIT 1</strong> with {confidence:.2f}% confidence.
                
                <strong>Analysis:</strong>
                <ul>
                    <li>Circuit 1 current: {input_data['current_1']:.3f}A (Abnormal)</li>
                    <li>Circuit 1 power loss: {input_data['p_l_1']:.1f}W (High)</li>
                    <li>Significant deviation from ideal operating conditions detected</li>
                    <li>Other circuits appear to be compensating</li>
                </ul>
                
                <strong>Recommendation:</strong> 
                <ul>
                    <li>Immediate inspection of Circuit 1 recommended</li>
                    <li>Check for loose connections, damaged components, or insulation issues</li>
                    <li>Monitor temperature at connection points</li>
                </ul>
            """,
            'Circuit 2 Fault': f"""
                The system detected a <strong>FAULT IN CIRCUIT 2</strong> with {confidence:.2f}% confidence.
                
                <strong>Analysis:</strong>
                <ul>
                    <li>Circuit 2 current: {input_data['current_2']:.3f}A (Abnormal)</li>
                    <li>Circuit 2 power loss: {input_data['p_l_2']:.1f}W (High)</li>
                    <li>Significant deviation from ideal operating conditions detected</li>
                    <li>Load imbalance detected across the system</li>
                </ul>
                
                <strong>Recommendation:</strong>
                <ul>
                    <li>Immediate inspection of Circuit 2 recommended</li>
                    <li>Verify breaker operation and contact integrity</li>
                    <li>Check for ground faults or short circuits</li>
                </ul>
            """,
            'Circuit 3 Fault': f"""
                The system detected a <strong>FAULT IN CIRCUIT 3</strong> with {confidence:.2f}% confidence.
                
                <strong>Analysis:</strong>
                <ul>
                    <li>Circuit 3 current: {input_data['current_3']:.3f}A (Abnormal)</li>
                    <li>Circuit 3 power loss: {input_data['p_l_3']:.1f}W (High)</li>
                    <li>Significant deviation from ideal operating conditions detected</li>
                    <li>System stability may be compromised</li>
                </ul>
                
                <strong>Recommendation:</strong>
                <ul>
                    <li>Immediate inspection of Circuit 3 recommended</li>
                    <li>Check transformer connections and windings</li>
                    <li>Inspect for environmental damage or corrosion</li>
                </ul>
            """
        }
        
        return explanations.get(prediction, "Unknown prediction")