"""
FastAPI Application for Credit Score Prediction
Main API endpoints and configuration
"""

import logging
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from models import (
    PredictRequest,
    PredictResponse,
    HealthResponse,
    ApplicationResponse,
    PaginatedApplications,
)
from utils import model_manager
from database import db
from config import ALLOWED_ORIGINS, API_TITLE, API_VERSION, API_DESCRIPTION

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    description=API_DESCRIPTION,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Health Check ====================


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"],
    summary="Health check endpoint",
)
async def health_check() -> HealthResponse:
    """
    Check API health status including model and database connection.

    Returns:
    - status: Overall health status
    - model_loaded: Whether the ML model is loaded
    - database_connected: Whether the database is connected
    - message: Detailed status message
    """
    status = "healthy"
    message_parts = []

    if not model_manager.model_loaded:
        status = "degraded"
        message_parts.append("Model not loaded")
    else:
        message_parts.append("Model loaded successfully")

    if db.connected:
        message_parts.append("Database connected")
    else:
        status = "degraded"
        message_parts.append("Database not connected")

    message = " | ".join(message_parts)

    return HealthResponse(
        status=status,
        model_loaded=model_manager.model_loaded,
        database_connected=db.connected,
        message=message,
    )


# ==================== Prediction Endpoint ====================


@app.post(
    "/predict",
    response_model=PredictResponse,
    tags=["Prediction"],
    summary="Predict credit score and loan approval",
)
async def predict(request: PredictRequest) -> PredictResponse:
    """
    Make a credit score prediction based on applicant information.

    **Input Fields:**
    - income: Annual income in USD
    - age: Age of applicant (18-100)
    - employment_years: Years of employment
    - loan_amount: Amount of loan requested
    - loan_term: Loan term in months
    - credit_history_length: Years of credit history
    - num_credit_lines: Number of active credit lines
    - num_delinquencies: Number of late payments
    - debt_to_income_ratio: Debt to income ratio (0-1)
    - savings_balance: Current savings balance

    **Returns:**
    - approval_score: Score from 0-100
    - approved: Boolean approval status
    - risk_level: LOW, MEDIUM, or HIGH
    - recommendation: Detailed recommendation message
    - prediction_id: ID of saved prediction (if database connected)
    """
    # Check model is loaded
    if not model_manager.model_loaded:
        logger.error("Model not loaded when prediction requested")
        raise HTTPException(status_code=503, detail="Model is not loaded. Try again later.")

    # Make prediction
    input_dict = request.dict()
    logger.info(f"Received prediction request with data: {input_dict}")
    prediction_result = model_manager.predict(input_dict)

    if prediction_result is None:
        logger.error("Prediction result is None - model.predict() failed")
        raise HTTPException(status_code=500, detail="Prediction failed. Please try again.")

    # Try to save to database
    prediction_id = None
    if db.connected:
        prediction_id = db.save_prediction(
            input_data=input_dict,
            approval_score=prediction_result["approval_score"],
            approved=prediction_result["approved"],
            risk_level=prediction_result["risk_level"],
            recommendation=prediction_result["recommendation"],
        )

    # Return response
    import datetime

    return PredictResponse(
        approval_score=prediction_result["approval_score"],
        approved=prediction_result["approved"],
        risk_level=prediction_result["risk_level"],
        recommendation=prediction_result["recommendation"],
        prediction_id=prediction_id,
        timestamp=datetime.datetime.utcnow(),
    )


# ==================== History Endpoints ====================


@app.get(
    "/applications",
    response_model=PaginatedApplications,
    tags=["History"],
    summary="Get application history with pagination",
)
async def get_applications(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(10, ge=1, le=100, description="Number of items per page"),
) -> PaginatedApplications:
    """
    Retrieve paginated list of all saved applications.

    **Query Parameters:**
    - page: Page number (default: 1)
    - page_size: Items per page (default: 10, max: 100)

    **Returns:**
    - items: List of ApplicationResponse objects
    - total: Total number of applications
    - page: Current page
    - page_size: Items per page
    - total_pages: Total number of pages
    """
    if not db.connected:
        logger.warning("Database not connected. Returning empty list.")
        return PaginatedApplications(
            items=[],
            total=0,
            page=page,
            page_size=page_size,
            total_pages=0,
        )

    result = db.get_applications(page=page, page_size=page_size)

    if result is None:
        raise HTTPException(status_code=500, detail="Failed to retrieve applications")

    return PaginatedApplications(
        items=result["items"],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"],
    )


@app.get(
    "/applications/{application_id}",
    response_model=ApplicationResponse,
    tags=["History"],
    summary="Get specific application details",
)
async def get_application(application_id: str) -> ApplicationResponse:
    """
    Retrieve details of a specific application by ID.

    **Path Parameters:**
    - application_id: UUID of the application

    **Returns:**
    - Full application details including input data, scores, and recommendation
    """
    if not db.connected:
        raise HTTPException(status_code=503, detail="Database not connected")

    app_data = db.get_application_by_id(application_id)

    if app_data is None:
        raise HTTPException(status_code=404, detail=f"Application {application_id} not found")

    return ApplicationResponse(
        id=app_data.get("id"),
        input_data=app_data.get("input_data", {}),
        approval_score=app_data.get("approval_score"),
        approved=app_data.get("approved"),
        risk_level=app_data.get("risk_level"),
        recommendation=app_data.get("recommendation"),
        created_at=app_data.get("created_at"),
    )


# ==================== Model Info Endpoint ====================


@app.get(
    "/model-info",
    tags=["Model"],
    summary="Get model information",
)
async def get_model_info():
    """
    Get information about the loaded ML model.

    Returns:
    - model_type: Type of model (XGBoost Classifier)
    - model_loaded: Whether model is loaded
    - num_features: Number of input features
    - features: List of feature names
    """
    return model_manager.get_model_info()


# ==================== Welcome Endpoint ====================


@app.get(
    "/",
    tags=["Welcome"],
    summary="Welcome message and API info",
)
async def root():
    """Welcome message with API documentation info"""
    return {
        "message": "Welcome to Credit Score Prediction API",
        "api_name": API_TITLE,
        "version": API_VERSION,
        "documentation": "/docs",
        "openapi_schema": "/openapi.json",
        "endpoints": {
            "health": "GET /health",
            "predict": "POST /predict",
            "applications": "GET /applications",
            "application_detail": "GET /applications/{id}",
            "model_info": "GET /model-info",
        },
    }


# ==================== Startup and Shutdown Events ====================


@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    logger.info("=" * 60)
    logger.info("🚀 FastAPI Application Starting")
    logger.info("=" * 60)

    # Check model
    if model_manager.model_loaded:
        logger.info("✓ ML model loaded successfully")
    else:
        logger.warning("⚠️  ML model failed to load - predictions will not work")

    # Check database
    if db.connected:
        logger.info("✓ Database connected successfully")
    else:
        logger.warning("⚠️  Database not connected - predictions will not be saved")

    logger.info("=" * 60)
    logger.info(f"📚 API Documentation: http://localhost:8000/docs")
    logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    logger.info("🛑 Application shutting down...")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
