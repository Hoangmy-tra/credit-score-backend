# Credit Score Prediction Backend API

FastAPI-based REST API for credit score prediction using XGBoost machine learning model.

## 📋 Features

- ✓ **XGBoost ML Model** - Trained credit score prediction model
- ✓ **Prediction Endpoint** - POST `/predict` for loan approval predictions
- ✓ **Health Check** - Monitor API and database status
- ✓ **Application History** - Retrieve past predictions with pagination
- ✓ **Supabase Integration** - PostgreSQL database for storing results
- ✓ **Pydantic Validation** - Automatic input validation
- ✓ **CORS Support** - Frontend integration ready
- ✓ **Interactive Docs** - Swagger UI at `/docs`

## 🛠️ Technology Stack

| Component | Technology |
|-----------|-----------|
| Framework | FastAPI 0.104+ |
| ASGI Server | Uvicorn |
| ML Model | XGBoost |
| Preprocessing | scikit-learn |
| Database | Supabase (PostgreSQL) |
| Validation | Pydantic |
| Documentation | OpenAPI/Swagger |

## 📦 Setup Instructions

### 1. Prerequisites

- Python 3.9+
- Supabase account (free tier available at supabase.com)
- pip or conda package manager

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup ML Model Files

Copy the model files to the `models/` directory:

```
credit-score-backend/
├── models/
│   ├── credit_score_model.pkl
│   ├── credit_score_model.json
│   ├── scaler.pkl
│   ├── feature_names.json
│   └── model_metadata.json
└── ...
```

### 5. Create `.env` File

Copy `.env.example` to `.env` and fill in your Supabase credentials:

```bash
cp .env.example .env
```

Edit `.env` with your Supabase credentials:

```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
```

### 6. Run Locally

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: **http://localhost:8000**

## 📚 API Endpoints

### Health Check
```
GET /health
```
Check API status, model loading, and database connection.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "database_connected": true,
  "message": "Model loaded successfully | Database connected"
}
```

### Credit Score Prediction
```
POST /predict
```
Predict credit score and loan approval based on applicant information.

**Request Body:**
```json
{
  "income": 75000,
  "age": 35,
  "employment_years": 10,
  "loan_amount": 200000,
  "loan_term": 360,
  "credit_history_length": 15,
  "num_credit_lines": 5,
  "num_delinquencies": 0,
  "debt_to_income_ratio": 0.40,
  "savings_balance": 50000
}
```

**Response:**
```json
{
  "approval_score": 72.5,
  "approved": true,
  "risk_level": "LOW",
  "recommendation": "✓ Approved! Your application has a strong credit profile.",
  "prediction_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2024-03-05T12:34:56"
}
```

### Get Applications History
```
GET /applications?page=1&page_size=10
```
Retrieve paginated list of all saved applications.

**Query Parameters:**
- `page` (int, default: 1) - Page number
- `page_size` (int, default: 10, max: 100) - Items per page

**Response:**
```json
{
  "items": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "input_data": { ... },
      "approval_score": 72.5,
      "approved": true,
      "risk_level": "LOW",
      "recommendation": "...",
      "created_at": "2024-03-05T12:34:56"
    }
  ],
  "total": 45,
  "page": 1,
  "page_size": 10,
  "total_pages": 5
}
```

### Get Application Details
```
GET /applications/{application_id}
```
Retrieve details of a specific application.

### Model Information
```
GET /model-info
```
Get information about the loaded ML model.

## 🔐 Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `SUPABASE_URL` | Supabase project URL | `https://xxxx.supabase.co` |
| `SUPABASE_KEY` | Supabase anon key | `eyJhbGc...` |
| `MODEL_PATH` | Path to XGBoost model | `./models/credit_score_model.pkl` |
| `SCALER_PATH` | Path to trained scaler | `./models/scaler.pkl` |
| `FEATURE_NAMES_PATH` | Path to feature names JSON | `./models/feature_names.json` |
| `LOG_LEVEL` | Logging level | `INFO` |

## 📖 Interactive API Documentation

After starting the server, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🗄️ Supabase Setup

### 1. Create Supabase Project
1. Go to https://supabase.com
2. Click "New Project"
3. Fill in project details
4. Wait for project creation

### 2. Get Credentials
1. Go to Project Settings → API
2. Copy `Project URL` and `anon public` key
3. Paste into `.env` file

### 3. Create Database Table

Execute this SQL in Supabase SQL editor:

```sql
-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create applications table
CREATE TABLE applications (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  input_data JSONB NOT NULL,
  approval_score DECIMAL NOT NULL,
  approved BOOLEAN NOT NULL,
  risk_level VARCHAR(20) NOT NULL,
  recommendation TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Create index on created_at for faster queries
CREATE INDEX idx_applications_created_at 
ON applications(created_at DESC);

-- Enable Row Level Security (RLS)
ALTER TABLE applications ENABLE ROW LEVEL SECURITY;

-- Create policy to allow anonymous users to insert
CREATE POLICY "Allow anon insert" ON applications
  FOR INSERT
  WITH CHECK (true);

-- Create policy to allow anonymous users to select
CREATE POLICY "Allow anon select" ON applications
  FOR SELECT
  USING (true);

-- Create policy to allow anon to update
CREATE POLICY "Allow anon update" ON applications
  FOR UPDATE
  USING (true);
```

## 🧪 Testing

### Manual Testing with cURL

```bash
# Health check
curl http://localhost:8000/health

# Prediction request
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "income": 75000,
    "age": 35,
    "employment_years": 10,
    "loan_amount": 200000,
    "loan_term": 360,
    "credit_history_length": 15,
    "num_credit_lines": 5,
    "num_delinquencies": 0,
    "debt_to_income_ratio": 0.40,
    "savings_balance": 50000
  }'

# Get applications
curl http://localhost:8000/applications?page=1&page_size=10
```

### Python Testing

```python
import requests

BASE_URL = "http://localhost:8000"

# Test prediction
response = requests.post(
    f"{BASE_URL}/predict",
    json={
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
)

print(response.json())
```

## 🚀 Deployment

### Deploy to Render.com

1. **Create Render Account** - Sign up at render.com

2. **Connect GitHub**
   - Link your GitHub repository
   - Ensure `.env` variables are in Render secrets

3. **Create WebService**
   - Select Python as environment
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port 8000`

4. **Set Environment Variables**
   - In Render dashboard → Environment
   - Add `SUPABASE_URL`, `SUPABASE_KEY`, etc.

5. **Deploy**
   - Push to GitHub
   - Render auto-deploys

**Production URL**: `https://your-api.onrender.com`

## 📋 Input Features Reference

| Feature | Type | Range | Description |
|---------|------|-------|-------------|
| `income` | float | 0+ | Annual income (USD) |
| `age` | int | 18-100 | Age of applicant |
| `employment_years` | int | 0-70 | Years employed |
| `loan_amount` | float | 0+ | Loan requested (USD) |
| `loan_term` | int | 6-360 | Loan term (months) |
| `credit_history_length` | int | 0-80 | Credit history (years) |
| `num_credit_lines` | int | 0-50 | Active credit lines |
| `num_delinquencies` | int | 0-10 | Late payments |
| `debt_to_income_ratio` | float | 0-1 | Debt/income ratio |
| `savings_balance` | float | 0+ | Savings (USD) |

## 🐛 Troubleshooting

### Model Not Loading
```
error: FileNotFoundError: Model files not found
```
**Solution**: Copy model files to `models/` directory:
```bash
cp ../models/* ./models/
```

### Database Connection Failed
```
error: Supabase credentials not found
```
**Solution**: Check `.env` file has correct credentials:
```bash
cat .env  # Verify SUPABASE_URL and SUPABASE_KEY are set
```

### CORS Error in Frontend
**Solution**: Update `ALLOWED_ORIGINS` in `config.py` with your frontend URL.

## 📝 Code Structure

```
credit-score-backend/
├── main.py              # FastAPI app & endpoints
├── models.py            # Pydantic request/response models
├── config.py            # Configuration & environment
├── database.py          # Supabase operations
├── utils.py             # Model loading & predictions
├── requirements.txt     # Python dependencies
├── .env.example         # Environment template
├── README.md            # This file
└── models/              # ML model files
    ├── credit_score_model.pkl
    ├── scaler.pkl
    ├── feature_names.json
    └── model_metadata.json
```

## 🔗 API Response Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad request (validation error) |
| 404 | Not found |
| 500 | Internal server error |
| 503 | Service unavailable (model/DB not ready) |

## 📄 License

MIT License - Feel free to use for personal and commercial projects.

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation at `/docs`
3. Check Supabase documentation: https://supabase.com/docs

---

**Created with ❤️ for VTI Academy Credit Score Prediction Project**
