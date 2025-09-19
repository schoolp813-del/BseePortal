-- BSEE Portal Database Schema for Supabase
-- Run this in your Supabase SQL Editor

-- Create students table
CREATE TABLE IF NOT EXISTS public.students (
    id SERIAL PRIMARY KEY,
    student_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    class_name VARCHAR(50) DEFAULT 'BSEE-1B',
    pin VARCHAR(8) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create announcements table
CREATE TABLE IF NOT EXISTS public.announcements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    priority VARCHAR(20) DEFAULT 'normal',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create assignments table
CREATE TABLE IF NOT EXISTS public.assignments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    due_date DATE NOT NULL,
    subject VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create fund_transactions table
CREATE TABLE IF NOT EXISTS public.fund_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    type VARCHAR(20) NOT NULL CHECK (type IN ('income', 'expense')),
    amount DECIMAL(10,2) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create attendance table
CREATE TABLE IF NOT EXISTS public.attendance (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id VARCHAR(50) NOT NULL REFERENCES students(student_id),
    date DATE NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('present', 'absent', 'late')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(student_id, date)
);

-- Enable Row Level Security (RLS)
ALTER TABLE public.students ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.announcements ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.assignments ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.fund_transactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.attendance ENABLE ROW LEVEL SECURITY;

-- Create policies for public access (adjust as needed for production)
CREATE POLICY "Allow public read access on students" ON public.students FOR SELECT USING (true);
CREATE POLICY "Allow public insert access on students" ON public.students FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public read access on announcements" ON public.announcements FOR SELECT USING (true);
CREATE POLICY "Allow public insert access on announcements" ON public.announcements FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public read access on assignments" ON public.assignments FOR SELECT USING (true);
CREATE POLICY "Allow public insert access on assignments" ON public.assignments FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public read access on fund_transactions" ON public.fund_transactions FOR SELECT USING (true);
CREATE POLICY "Allow public insert access on fund_transactions" ON public.fund_transactions FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public read access on attendance" ON public.attendance FOR SELECT USING (true);
CREATE POLICY "Allow public insert access on attendance" ON public.attendance FOR INSERT WITH CHECK (true);

-- Insert sample data
INSERT INTO public.students (student_id, name, class_name, pin) VALUES
('BSEE2021001', 'John Doe', 'BSEE-1B', '0014JK2L'),
('BSEE2021002', 'Jane Smith', 'BSEE-1B', '002M9P3Q'),
('BSEE2021003', 'Mike Johnson', 'BSEE-1B', '003R5T7U'),
('BSEE2021004', 'Sarah Wilson', 'BSEE-1B', '004V8X9Y'),
('BSEE2021005', 'David Brown', 'BSEE-1B', '005Z1A2B')
ON CONFLICT (student_id) DO NOTHING;

INSERT INTO public.announcements (id, title, content, priority) VALUES
(gen_random_uuid(), 'Welcome to BSEE Portal', 'Welcome to the official BSEE-1B class portal. Here you can access announcements, assignments, funds information, and track attendance.', 'high'),
(gen_random_uuid(), 'Assignment Deadline Reminder', 'Don''t forget to submit your Circuit Analysis assignment by Friday, February 16th.', 'medium'),
(gen_random_uuid(), 'Class Fund Update', 'Our current class fund balance is $450. Great job everyone on contributing to our fund!', 'normal')
ON CONFLICT DO NOTHING;

INSERT INTO public.assignments (id, title, description, due_date, subject) VALUES
(gen_random_uuid(), 'Circuit Analysis Lab Report', 'Complete the lab report for the RC circuit analysis experiment conducted in class.', '2024-02-20', 'Circuit Analysis'),
(gen_random_uuid(), 'Digital Logic Design Project', 'Design and implement a 4-bit counter using digital logic gates.', '2024-02-25', 'Digital Logic')
ON CONFLICT DO NOTHING;

INSERT INTO public.fund_transactions (id, type, amount, description, category) VALUES
(gen_random_uuid(), 'income', 500.00, 'Initial class fund collection', 'collection'),
(gen_random_uuid(), 'expense', 50.00, 'Class party snacks', 'events')
ON CONFLICT DO NOTHING;

INSERT INTO public.attendance (id, student_id, date, status) VALUES
(gen_random_uuid(), 'BSEE2021001', '2024-01-15', 'present'),
(gen_random_uuid(), 'BSEE2021002', '2024-01-15', 'present'),
(gen_random_uuid(), 'BSEE2021003', '2024-01-15', 'late'),
(gen_random_uuid(), 'BSEE2021004', '2024-01-15', 'present'),
(gen_random_uuid(), 'BSEE2021005', '2024-01-15', 'absent')
ON CONFLICT DO NOTHING;

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_students_student_id ON public.students(student_id);
CREATE INDEX IF NOT EXISTS idx_announcements_created_at ON public.announcements(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_assignments_due_date ON public.assignments(due_date);
CREATE INDEX IF NOT EXISTS idx_fund_transactions_created_at ON public.fund_transactions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_attendance_student_date ON public.attendance(student_id, date);