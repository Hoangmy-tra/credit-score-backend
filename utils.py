"""
Utility functions for model loading and predictions
"""

import json
import logging
import numpy as np
import joblib
from typing import Optional, List, Tuple
from config import MODEL_PATH, SCALER_PATH, FEATURE_NAMES_PATH

logger = logging.getLogger(__name__)


class ModelManager:
    """Manages ML model loading and predictions"""

    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names: List[str] = []
        self.model_loaded = False
        self.load_model()

    def load_model(self) -> bool:
        """Load model, scaler, and feature names"""
        try:
            # Load model
            self.model = joblib.load(MODEL_PATH)
            logger.info(f"✓ Model loaded from {MODEL_PATH}")

            # Load scaler
            self.scaler = joblib.load(SCALER_PATH)
            logger.info(f"✓ Scaler loaded from {SCALER_PATH}")

            # Load feature names
            with open(FEATURE_NAMES_PATH, "r") as f:
                self.feature_names = json.load(f)
            logger.info(f"✓ Feature names loaded: {len(self.feature_names)} features")

            self.model_loaded = True
            logger.info("✓ All model components loaded successfully")
            return True

        except FileNotFoundError as e:
            logger.error(f"✗ Model files not found: {str(e)}")
            logger.error(f"  Expected files:")
            logger.error(f"  - {MODEL_PATH}")
            logger.error(f"  - {SCALER_PATH}")
            logger.error(f"  - {FEATURE_NAMES_PATH}")
            self.model_loaded = False
            return False

        except Exception as e:
            logger.error(f"✗ Error loading model: {str(e)}")
            self.model_loaded = False
            return False

    def preprocess_input(self, input_data: dict) -> Optional[np.ndarray]:
        """
        Preprocess input data for model prediction
        Returns: scaled feature array
        """
        try:
            # Extract features in correct order
            features = [input_data[name] for name in self.feature_names]
            X = np.array(features).reshape(1, -1)

            # Scale features
            X_scaled = self.scaler.transform(X)
            return X_scaled

        except KeyError as e:
            logger.error(f"✗ Missing required feature: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"✗ Error preprocessing input: {str(e)}")
            return None

    def predict(self, input_data: dict) -> Optional[dict]:
        """
        Make prediction on input data
        Returns: dict with prediction results
        """
        if not self.model_loaded:
            logger.error("Model not loaded")
            return None

        try:
            # Preprocess input
            X_scaled = self.preprocess_input(input_data)
            if X_scaled is None:
                logger.error("Preprocessing failed - returned None")
                return None

            logger.info(f"Input features shape: {X_scaled.shape}")
            logger.info(f"Input features: {X_scaled}")

            # Get prediction and probability
            prediction = self.model.predict(X_scaled)[0]  # 0 or 1
            probability = self.model.predict_proba(X_scaled)[0]  # [prob_0, prob_1]

            logger.info(f"Prediction: {prediction}, Probability: {probability}")

            # Calculate approval score (0-100)
            approval_score = probability[1] * 100  # Probability of approval

            # Determine approval status
            approved = bool(prediction)

            # Determine risk level based on score
            if approval_score >= 70:
                risk_level = "LOW"
            elif approval_score >= 40:
                risk_level = "MEDIUM"
            else:
                risk_level = "HIGH"

            # Generate recommendation
            recommendation = self._generate_recommendation(approved, risk_level, approval_score)

            logger.info(
                f"✓ Prediction: Approved={approved}, Score={approval_score:.2f}, Risk={risk_level}"
            )

            return {
                "approval_score": float(round(approval_score, 2)),  # Convert to Python float
                "approved": bool(approved),  # Ensure it's a Python bool
                "risk_level": str(risk_level),  # Ensure it's a Python str
                "recommendation": str(recommendation),  # Ensure it's a Python str
            }

        except Exception as e:
            logger.error(f"✗ Error during prediction: {str(e)}")
            return None

    @staticmethod
    def _generate_recommendation(approved: bool, risk_level: str, score: float) -> str:
        """Generate recommendation message based on prediction"""
        if approved:
            if risk_level == "LOW":
                return "✓ Approved! Your application has a strong credit profile. Loan approved with favorable terms."
            elif risk_level == "MEDIUM":
                return "○ Approved with caution. Your application is approved but may have moderate interest rates."
            else:
                return "⚠ Approved with conditions. Additional documentation or collateral may be required."
        else:
            if score > 30:
                return "✗ Rejected. Your credit score is below threshold. Consider improving your credit history and reapply."
            else:
                return "✗ Rejected. Your credit profile needs significant improvement. Please contact our support team for guidance."

    def get_model_info(self) -> dict:
        """Get information about the loaded model"""
        return {
            "model_type": "XGBoost Classifier",
            "model_loaded": self.model_loaded,
            "num_features": len(self.feature_names),
            "features": self.feature_names,
            "model_path": MODEL_PATH,
            "scaler_path": SCALER_PATH,
        }


# Global model manager instance
model_manager = ModelManager()
