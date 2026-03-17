# Backend Setup Guide

## Quick Start (5 minutes)

### Step 1: Copy Model Files
```bash
# Model files should already be in models/ directory
ls models/  # Verify these files exist:
# - credit_score_model.pkl
# - credit_score_model.json
# - scaler.pkl
# - feature_names.json
# - model_metadata.json
```

### Step 2: Setup Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Setup Supabase

**Option A: Using Existing Supabase Project**
1. Go to your Supabase project dashboard
2. Click "SQL Editor" in left sidebar
3. Click "New query"
4. Copy all SQL from `schema.sql`
5. Paste and click "Run"

**Option B: Using Supabase CLI**
```bash
# Install Supabase CLI
npm install -g supabase

# Login
supabase login

# Run migrations
supabase db push
```

### Step 5: Create .env File

```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key-from-api-settings
```

To get credentials:
1. Go to Supabase Project Settings
2. Click "API" in left sidebar
3. Copy "Project URL" and paste as SUPABASE_URL
4. Copy "anon public" key and paste as SUPABASE_KEY

### Step 6: Run Server

```bash
# Using main.py:
python main.py

# Or using uvicorn:
uvicorn main:app --reload

# The API will be at http://localhost:8000
```

### Step 7: Test API

**Option A: Swagger UI (Interactive)**
- Open browser: http://localhost:8000/docs
- Click "Try it out" on any endpoint

**Option B: cURL**
```bash
# Health check
curl http://localhost:8000/health

# Make prediction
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
```

**Option C: Python**
```python
import requests

response = requests.post(
    "http://localhost:8000/predict",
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

## 🔧 Configuration

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| SUPABASE_URL | ✓ | - | Supabase project URL |
| SUPABASE_KEY | ✓ | - | Supabase anon key |
| MODEL_PATH | | ./models/credit_score_model.pkl | |
| SCALER_PATH | | ./models/scaler.pkl | |
| FEATURE_NAMES_PATH | | ./models/feature_names.json | |
| LOG_LEVEL | | INFO | INFO, DEBUG, WARNING, ERROR |
| API_PORT | | 8000 | Port to run on |
| API_HOST | | 0.0.0.0 | Host to bind to |

### CORS Configuration

Edit `config.py` to add your frontend URLs:

```python
ALLOWED_ORIGINS = [
    "http://localhost:3000",      # Local frontend
    "https://your-app.vercel.app", # Production frontend
]
```

## 🗄️ Database Setup Details

### Table Schema

```sql
applications (
  id UUID PRIMARY KEY,              -- Auto-generated
  input_data JSONB,                -- Full input data
  approval_score DECIMAL(5,2),     -- 0-100
  approved BOOLEAN,                -- true/false
  risk_level VARCHAR(20),          -- LOW, MEDIUM, HIGH
  recommendation TEXT,             -- Recommendation message
  created_at TIMESTAMP,            -- Auto-set
  updated_at TIMESTAMP,            -- Auto-updated
  application_status VARCHAR(50),  -- submitted
  notes TEXT                       -- Optional notes
)
```

### Indexes

- `idx_applications_created_at` - For fast date sorting
- `idx_applications_approved` - For filtering by approval status
- `idx_applications_risk_level` - For filtering by risk
- `idx_applications_input_data_gin` - For searching in JSON data

## 📝 API Documentation

### Auto-Generated Docs

After starting the server:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 🚀 Deployment to Render

### 1. Prepare for Deployment

```bash
# Push code to GitHub
git add .
git commit -m "Backend implementation"
git push origin main
```

### 2. Create Render Service

1. Log in to render.com
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Fill in:
   - **Name**: credit-score-api
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port 8000`

### 3. Set Environment Variables

1. In Render dashboard, go to "Environment"
2. Add:
   ```
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_KEY=your-anon-key
   ```

### 4. Deploy

Click "Create Web Service" - Render auto-deploys when you push.

**Your API URL**: `https://your-service-name.onrender.com`

## 🐛 Troubleshooting

### Issue: "Model not loaded"
```
error: Model files not found
```
**Solution**: 
```bash
# Check model files exist
ls models/

# If missing, copy from training directory:
cp ../models/* ./models/
```

### Issue: "Database not connected"
```
error: Supabase credentials not found
```
**Solution**:
```bash
# Check .env has correct credentials
cat .env

# Re-enter credentials:
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
```

### Issue: CORS error in frontend
```
error: Access to XMLHttpRequest blocked by CORS
```
**Solution**: Update `ALLOWED_ORIGINS` in `config.py`:
```python
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "https://your-frontend.vercel.app",
]
```

### Issue: Port 8000 already in use
```
error: Address already in use
```
**Solution**: Use different port:
```bash
uvicorn main:app --port 8001
```

## 📚 Project Structure

```
credit-score-backend/
├── main.py                    # FastAPI app with all endpoints
├── models.py                  # Pydantic request/response schemas
├── config.py                  # Configuration & env variables
├── database.py                # Supabase database operations
├── utils.py                   # Model loading & predictions
├── models/                    # ML model files
│   ├── credit_score_model.pkl
│   ├── credit_score_model.json
│   ├── scaler.pkl
│   ├── feature_names.json
│   └── model_metadata.json
├── requirements.txt           # Python dependencies
├── README.md                  # API documentation
├── schema.sql                 # Database schema
├── setup.md                   # This file
├── .env.example               # Environment template
└── .gitignore                 # Git ignore rules
```

## ✅ Verification Checklist

After setup, verify:

- [ ] Virtual environment created and activated
- [ ] All dependencies installed (`pip list | grep fastapi`)
- [ ] Model files exist in `models/` directory
- [ ] `.env` file created with Supabase credentials
- [ ] Supabase table `applications` created
- [ ] Server starts without errors (`python main.py`)
- [ ] Swagger docs accessible at `/docs`
- [ ] Health check works (`GET /health`)
- [ ] Prediction works (`POST /predict`)
- [ ] Data saved to Supabase database

## 🎉 You're Ready!

Backend is now ready. Next steps:
1. Build the frontend (Next.js frontend)
2. Deploy to Render
3. Deploy frontend to Vercel
4. Test end-to-end integration

For questions, check:
- API docs at `/docs`
- README.md for endpoint details
- Supabase docs: https://supabase.com/docs
