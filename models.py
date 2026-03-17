"""
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PredictRequest(BaseModel):
    """Request model for credit score prediction"""
    income: float = Field(..., ge=0, description="Annual income (USD)")
    age: int = Field(..., ge=18, le=100, description="Age (years)")
    employment_years: int = Field(..., ge=0, le=70, description="Years of employment")
    loan_amount: float = Field(..., ge=0, description="Loan amount requested (USD)")
    loan_term: int = Field(..., ge=6, le=360, description="Loan term (months)")
    credit_history_length: int = Field(..., ge=0, le=80, description="Credit history length (years)")
    num_credit_lines: int = Field(..., ge=0, le=50, description="Number of active credit lines")
    num_delinquencies: int = Field(..., ge=0, le=10, description="Number of delinquencies")
    debt_to_income_ratio: float = Field(..., ge=0, le=1, description="Debt to income ratio (0-1)")
    savings_balance: float = Field(..., ge=0, description="Savings balance (USD)")

    class Config:
        json_schema_extra = {
            "example": {
                "income": 75000,
                "age": 35,
                "employment_years": 10,
                "loan_amount": 200000,
                "loan_term": 360,
                "credit_history_length": 15,
                "num_credit_lines": 5,
                "num_delinquencies": 0,
                "debt_to_income_ratio": 0.40,
                "savings_balance": 50000,
            }
        }


class PredictResponse(BaseModel):
    """Response model for credit score prediction"""
    approval_score: float = Field(..., ge=0, le=100, description="Approval score (0-100)")
    approved: bool = Field(..., description="Whether approved or not")
    risk_level: str = Field(..., description="Risk level: LOW, MEDIUM, HIGH")
    recommendation: str = Field(..., description="Recommendation message")
    prediction_id: Optional[str] = Field(None, description="ID of saved prediction in database")
    timestamp: Optional[datetime] = Field(None, description="Timestamp of prediction")


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str = Field(..., description="Status: healthy, degraded, unhealthy")
    model_loaded: bool = Field(..., description="Whether model is loaded")
    database_connected: bool = Field(..., description="Whether database is connected")
    message: str = Field(..., description="Status message")


class ApplicationResponse(BaseModel):
    """Response model for saved application"""
    id: str = Field(..., description="Application ID (UUID)")
    input_data: dict = Field(..., description="Input data as JSONB")
    approval_score: float = Field(..., description="Approval score")
    approved: bool = Field(..., description="Approval status")
    risk_level: str = Field(..., description="Risk level")
    recommendation: str = Field(..., description="Recommendation")
    created_at: datetime = Field(..., description="Creation timestamp")


class PaginatedApplications(BaseModel):
    """Response model for paginated applications"""
    items: list[ApplicationResponse] = Field(..., description="List of applications")
    total: int = Field(..., description="Total number of applications")
    page: int = Field(..., description="Current page")
    page_size: int = Field(..., description="Page size")
    total_pages: int = Field(..., description="Total number of pages")
