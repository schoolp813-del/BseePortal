# BSEE Portal - Class BSEE-1B Mobile App

A comprehensive mobile application for managing class activities, built with Expo React Native, FastAPI, and Supabase.

## 🚀 Features

### Mobile App
- **Student Authentication**: Custom Student ID + 8-character PIN system
- **Home Dashboard**: Quick access to all features with recent announcements
- **Announcements**: View class updates with priority levels (high, medium, normal)
- **Assignments**: Track assignments with due dates, subjects, and submission status
- **Class Funds**: Monitor fund balance and transaction history
- **Attendance**: View attendance records and statistics
- **Profile & Settings**: Manage profile information and app settings
- **Bottom Navigation**: Easy access to all major features

### Backend API
- **Comprehensive CRUD Operations**: Full API for all data management
- **Supabase Integration**: Authentication and database management
- **Student Management**: Create and manage student accounts
- **Content Management**: APIs for announcements, assignments, funds, attendance
- **Security**: Row-level security policies and input validation

## 🏗️ Tech Stack

- **Frontend**: Expo React Native, TypeScript, React Navigation
- **Backend**: FastAPI (Python), Async/Await
- **Database**: Supabase (PostgreSQL)
- **Authentication**: Custom implementation with Supabase
- **State Management**: React Hooks + AsyncStorage
- **UI Components**: React Native + Expo Vector Icons

## 📋 Prerequisites

1. **Supabase Project**: You need an active Supabase project
2. **Database Setup**: Run the provided SQL schema
3. **Environment Configuration**: Set up environment variables

## 🛠️ Setup Instructions

### 1. Database Setup (REQUIRED)

The app requires Supabase database tables to function. Follow these steps:

1. **Go to your Supabase project**:
   - Navigate to https://supabase.com/dashboard
   - Select your project: `bzqcixfzdpxeoxaezcoi`

2. **Set up database schema**:
   - Go to the SQL Editor in your Supabase dashboard
   - Copy the contents of `supabase_schema.sql`
   - Paste and run the SQL to create all required tables
   - This will create: students, announcements, assignments, fund_transactions, attendance

3. **Verify setup**:
   ```bash
   curl -X POST http://localhost:8001/api/init-data
   ```
   Should return: `{"message": "Sample data initialized successfully"}`

### 2. Sample Student Accounts

After database setup, you can use these sample accounts:

| Student ID | PIN | Name |
|------------|-----|------|
| BSEE2021001 | 0014JK2L | John Doe |
| BSEE2021002 | 002M9P3Q | Jane Smith |
| BSEE2021003 | 003R5T7U | Mike Johnson |
| BSEE2021004 | 004V8X9Y | Sarah Wilson |
| BSEE2021005 | 005Z1A2B | David Brown |

### 3. Environment Configuration

**Frontend** (`frontend/.env`):
```env
EXPO_PACKAGER_PROXY_URL="http://localhost:8081"
EXPO_PACKAGER_HOSTNAME="localhost"
EXPO_PUBLIC_BACKEND_URL="http://localhost:8081"
EXPO_PUBLIC_SUPABASE_URL="https://bzqcixfzdpxeoxaezcoi.supabase.co"
EXPO_PUBLIC_SUPABASE_ANON_KEY="your_anon_key_here"
```

**Backend** (`backend/.env`):
```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
SUPABASE_URL="https://bzqcixfzdpxeoxaezcoi.supabase.co"
SUPABASE_ANON_KEY="your_anon_key_here"
```

## 🚀 Running the Application

### Backend Server
```bash
cd backend
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### Mobile App
```bash
cd frontend
yarn install
yarn start
```

### Admin Interface
Open `/app/admin/index.html` in your browser for setup instructions and admin tools.

## 📱 Mobile App Structure

```
app/
├── index.tsx          # Entry point with auth check
├── auth.tsx           # Login screen
├── home.tsx           # Dashboard with quick access
├── announcements.tsx  # Announcements list
├── assignments.tsx    # Assignments with due dates
├── funds.tsx          # Fund tracking and transactions
├── attendance.tsx     # Attendance records and stats
├── menu.tsx           # Settings and profile access
├── profile.tsx        # Profile management
└── settings.tsx       # App settings
```

## 🔐 Authentication System

- **PIN Format**: 8 characters (last 4 digits of Student ID + 4 random alphanumeric)
- **Session Management**: JWT-like tokens stored in AsyncStorage
- **Security**: Supabase RLS policies for data access control

## 📊 API Endpoints

### Authentication
- `POST /api/auth/login` - Student login with ID and PIN

### Students
- `GET /api/students` - List all students
- `POST /api/students` - Create new student

### Announcements
- `GET /api/announcements` - List announcements
- `POST /api/announcements` - Create announcement

### Assignments
- `GET /api/assignments` - List assignments
- `POST /api/assignments` - Create assignment

### Funds
- `GET /api/funds/transactions` - List transactions
- `GET /api/funds/balance` - Get current balance
- `POST /api/funds/transactions` - Add transaction

### Attendance
- `GET /api/attendance` - List attendance records
- `POST /api/attendance` - Record attendance

## 🚨 Important Notes

1. **Database Setup Required**: The app will not work without setting up Supabase tables
2. **Environment Variables**: Make sure all environment variables are correctly set
3. **Supabase Project**: Ensure your Supabase project is active and accessible
4. **Mobile Testing**: Use Expo Go app or simulator for testing

## 📞 Support

For issues or questions:
1. Check the admin setup guide at `/app/admin/index.html`
2. Verify database setup using the provided SQL schema
3. Test API endpoints with curl commands
4. Check logs for debugging information

---

**Built for BSEE-1B Class** | Version 1.0.0
