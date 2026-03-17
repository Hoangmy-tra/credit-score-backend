"""
Configuration for Credit Score Prediction API
Environment variables and settings
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
SUPABASE_TABLE = "applications"

# API Configuration
API_TITLE = "Credit Score Prediction API"
API_VERSION = "1.0.0"
API_DESCRIPTION = "ML-powered API for predicting credit scores and loan approvals"

# Model Configuration
MODEL_PATH = os.getenv("MODEL_PATH", "./models/credit_score_model.pkl")
SCALER_PATH = os.getenv("SCALER_PATH", "./models/scaler.pkl")
FEATURE_NAMES_PATH = os.getenv("FEATURE_NAMES_PATH", "./models/feature_names.json")

# CORS Configuration
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:4000",
    "https://localhost:3000",
    "https://your-app.vercel.app",  # Update with your actual frontend URL
]

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
