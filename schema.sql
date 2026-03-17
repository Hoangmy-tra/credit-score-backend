-- ============================================================
-- Credit Score Prediction - Supabase Schema Setup
-- ============================================================
-- Execute this SQL in Supabase SQL Editor to setup the database
-- ============================================================

-- 1. Create UUID extension (if not exists)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 2. Create applications table
CREATE TABLE IF NOT EXISTS public.applications (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  
  -- Input data stored as JSONB for flexibility
  input_data JSONB NOT NULL,
  
  -- Prediction results
  approval_score DECIMAL(5, 2) NOT NULL CHECK (approval_score >= 0 AND approval_score <= 100),
  approved BOOLEAN NOT NULL,
  risk_level VARCHAR(20) NOT NULL CHECK (risk_level IN ('LOW', 'MEDIUM', 'HIGH')),
  recommendation TEXT NOT NULL,
  
  -- Timestamps
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  
  -- Metadata
  application_status VARCHAR(50) DEFAULT 'submitted',
  notes TEXT
);

-- 3. Create indexes for better query performance
-- Index on created_at for sorting and filtering by date
CREATE INDEX idx_applications_created_at 
ON public.applications(created_at DESC);

-- Index on approved status for filtering
CREATE INDEX idx_applications_approved 
ON public.applications(approved);

-- Index on risk_level for filtering
CREATE INDEX idx_applications_risk_level 
ON public.applications(risk_level);

-- GIN index on input_data JSONB for searching
CREATE INDEX idx_applications_input_data_gin 
ON public.applications USING GIN (input_data);

-- 4. Create function to auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION public.update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 5. Create trigger to call function on update
CREATE TRIGGER update_applications_updated_at
BEFORE UPDATE ON public.applications
FOR EACH ROW
EXECUTE FUNCTION public.update_updated_at_column();

-- 6. Enable Row Level Security (RLS)
ALTER TABLE public.applications ENABLE ROW LEVEL SECURITY;

-- 7. Create RLS policies for anonymous users (Supabase anonimous key)
-- Allow anonymous users to INSERT
CREATE POLICY "Allow anon insert" ON public.applications
  FOR INSERT
  WITH CHECK (true);

-- Allow anonymous users to SELECT (read all)
CREATE POLICY "Allow anon select" ON public.applications
  FOR SELECT
  USING (true);

-- Allow anonymous users to UPDATE
CREATE POLICY "Allow anon update" ON public.applications
  FOR UPDATE
  USING (true);

-- Allow anonymous users to DELETE
CREATE POLICY "Allow anon delete" ON public.applications
  FOR DELETE
  USING (true);

-- ============================================================
-- Sample Queries for Testing
-- ============================================================

-- Insert sample data (for testing)
-- INSERT INTO public.applications (input_data, approval_score, approved, risk_level, recommendation)
-- VALUES (
--   '{
--     "income": 75000,
--     "age": 35,
--     "employment_years": 10,
--     "loan_amount": 200000,
--     "loan_term": 360,
--     "credit_history_length": 15,
--     "num_credit_lines": 5,
--     "num_delinquencies": 0,
--     "debt_to_income_ratio": 0.4,
--     "savings_balance": 50000
--   }',
--   72.5,
--   true,
--   'LOW',
--   '✓ Approved! Your application has a strong credit profile.'
-- );

-- Get total count
-- SELECT COUNT(*) FROM public.applications;

-- Get latest 10 applications
-- SELECT * FROM public.applications ORDER BY created_at DESC LIMIT 10;

-- Get approved applications
-- SELECT * FROM public.applications WHERE approved = true;

-- Get applications by risk level
-- SELECT * FROM public.applications WHERE risk_level = 'HIGH';

-- ============================================================
-- Cleanup (optional - only if you need to reset)
-- ============================================================

-- DROP TRIGGER IF EXISTS update_applications_updated_at ON public.applications;
-- DROP FUNCTION IF EXISTS public.update_updated_at_column();
-- DROP TABLE IF EXISTS public.applications CASCADE;
