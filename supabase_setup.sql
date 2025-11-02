-- Supabase Database Schema for Hematology AI
-- Run this SQL in Supabase SQL Editor

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Table: images (เก็บข้อมูลรูปภาพ)
CREATE TABLE IF NOT EXISTS images (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    filename TEXT NOT NULL,
    original_name TEXT,
    file_size BIGINT,
    storage_path TEXT NOT NULL,
    storage_url TEXT,
    upload_time TIMESTAMP DEFAULT NOW(),
    user_id TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Table: training_data (เก็บข้อมูล Training Dataset)
CREATE TABLE IF NOT EXISTS training_data (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    image_id UUID REFERENCES images(id) ON DELETE CASCADE,
    filename TEXT NOT NULL,
    label INTEGER,
    label_name TEXT,
    label_display TEXT,
    ai_prediction INTEGER,
    ai_confidence FLOAT,
    image_url TEXT,
    saved_image_path TEXT,
    upload_time TIMESTAMP DEFAULT NOW(),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Table: predictions (เก็บผลการวิเคราะห์)
CREATE TABLE IF NOT EXISTS predictions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    image_id UUID REFERENCES images(id) ON DELETE CASCADE,
    predicted_class INTEGER NOT NULL,
    confidence FLOAT NOT NULL,
    probabilities JSONB,
    step_results JSONB,
    apl_detected BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_images_upload_time ON images(upload_time);
CREATE INDEX IF NOT EXISTS idx_training_data_label ON training_data(label);
CREATE INDEX IF NOT EXISTS idx_training_data_created_at ON training_data(created_at);
CREATE INDEX IF NOT EXISTS idx_predictions_image_id ON predictions(image_id);
CREATE INDEX IF NOT EXISTS idx_predictions_created_at ON predictions(created_at);

-- Enable Row Level Security (RLS)
ALTER TABLE images ENABLE ROW LEVEL SECURITY;
ALTER TABLE training_data ENABLE ROW LEVEL SECURITY;
ALTER TABLE predictions ENABLE ROW LEVEL SECURITY;

-- Create policies for public access (adjust as needed for security)
-- For now, allow public read/write (you should restrict this for production)

-- Images: Allow public read/write
CREATE POLICY "Allow public read on images" ON images
    FOR SELECT USING (true);

CREATE POLICY "Allow public insert on images" ON images
    FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public update on images" ON images
    FOR UPDATE USING (true);

-- Training Data: Allow public read/write
CREATE POLICY "Allow public read on training_data" ON training_data
    FOR SELECT USING (true);

CREATE POLICY "Allow public insert on training_data" ON training_data
    FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public update on training_data" ON training_data
    FOR UPDATE USING (true);

CREATE POLICY "Allow public delete on training_data" ON training_data
    FOR DELETE USING (true);

-- Predictions: Allow public read/write
CREATE POLICY "Allow public read on predictions" ON predictions
    FOR SELECT USING (true);

CREATE POLICY "Allow public insert on predictions" ON predictions
    FOR INSERT WITH CHECK (true);

-- Create storage bucket for images (if not exists)
-- Note: This needs to be done via Supabase Dashboard or Storage API
-- Bucket name: 'images'
-- Public: true (or false for private)

-- Function: Update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_images_updated_at BEFORE UPDATE ON images
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_training_data_updated_at BEFORE UPDATE ON training_data
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- View: Training Dataset Summary
CREATE OR REPLACE VIEW training_dataset_summary AS
SELECT 
    label,
    label_name,
    COUNT(*) as count,
    MIN(upload_time) as first_upload,
    MAX(upload_time) as last_upload
FROM training_data
WHERE label IS NOT NULL
GROUP BY label, label_name
ORDER BY label;

-- View: Prediction Statistics
CREATE OR REPLACE VIEW prediction_stats AS
SELECT 
    DATE(created_at) as date,
    COUNT(*) as total_predictions,
    COUNT(CASE WHEN apl_detected THEN 1 END) as apl_detections,
    AVG(confidence) as avg_confidence
FROM predictions
GROUP BY DATE(created_at)
ORDER BY date DESC;

