from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import random
import string
from supabase import create_client, Client
import hashlib

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Supabase connection
supabase_url = os.environ['SUPABASE_URL']
supabase_key = os.environ['SUPABASE_ANON_KEY']
supabase: Client = create_client(supabase_url, supabase_key)

# Create the main app without a prefix
app = FastAPI(title="BSEE Portal API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Pydantic Models
class StudentCreate(BaseModel):
    student_id: str
    name: str
    class_name: str = "BSEE-1B"

class StudentLogin(BaseModel):
    student_id: str
    pin: str

class StudentResponse(BaseModel):
    student_id: str
    name: str
    class_name: str
    created_at: str

class AnnouncementCreate(BaseModel):
    title: str
    content: str
    priority: str = "normal"

class AnnouncementResponse(BaseModel):
    id: str
    title: str
    content: str
    priority: str
    created_at: str

class AssignmentCreate(BaseModel):
    title: str
    description: str
    due_date: str
    subject: str

class AssignmentResponse(BaseModel):
    id: str
    title: str
    description: str
    due_date: str
    subject: str
    created_at: str

class FundTransactionCreate(BaseModel):
    type: str  # income or expense
    amount: float
    description: str
    category: str

class FundTransactionResponse(BaseModel):
    id: str
    type: str
    amount: float
    description: str
    category: str
    created_at: str

class AttendanceRecord(BaseModel):
    student_id: str
    date: str
    status: str  # present, absent, late
    
class AttendanceResponse(BaseModel):
    id: str
    student_id: str
    date: str
    status: str
    created_at: str

# Utility functions
def generate_pin(student_id: str) -> str:
    """Generate 8-character PIN: last 4 digits of student ID + 4 random alphanumeric"""
    # Get last 4 digits of student ID
    last_four = student_id[-4:] if len(student_id) >= 4 else student_id.zfill(4)
    
    # Generate 4 random alphanumeric characters
    random_chars = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    
    return last_four + random_chars

async def create_sample_data():
    """Create sample students and data"""
    try:
        # Sample students for BSEE-1B
        sample_students = [
            {"student_id": "BSEE2021001", "name": "John Doe"},
            {"student_id": "BSEE2021002", "name": "Jane Smith"},
            {"student_id": "BSEE2021003", "name": "Mike Johnson"},
            {"student_id": "BSEE2021004", "name": "Sarah Wilson"},
            {"student_id": "BSEE2021005", "name": "David Brown"},
        ]
        
        for student_data in sample_students:
            pin = generate_pin(student_data["student_id"])
            
            # Check if student exists in Supabase
            result = supabase.table('students').select('*').eq('student_id', student_data["student_id"]).execute()
            
            if not result.data:
                # Create student in Supabase
                supabase.table('students').insert({
                    'student_id': student_data["student_id"],
                    'name': student_data["name"],
                    'class_name': 'BSEE-1B',
                    'pin': pin,
                    'created_at': datetime.utcnow().isoformat()
                }).execute()
                
                print(f"Created student: {student_data['name']} (ID: {student_data['student_id']}, PIN: {pin})")
        
        # Create sample announcements
        sample_announcements = [
            {
                "title": "Welcome to BSEE Portal",
                "content": "Welcome to the official BSEE-1B class portal. Here you can access announcements, assignments, funds information, and track attendance.",
                "priority": "high"
            },
            {
                "title": "Assignment Deadline Reminder",
                "content": "Don't forget to submit your Circuit Analysis assignment by Friday, February 16th.",
                "priority": "medium"
            },
            {
                "title": "Class Fund Update",
                "content": "Our current class fund balance is $450. Great job everyone on contributing to our fund!",
                "priority": "normal"
            }
        ]
        
        for ann in sample_announcements:
            result = supabase.table('announcements').select('*').eq('title', ann["title"]).execute()
            if not result.data:
                supabase.table('announcements').insert({
                    'id': str(uuid.uuid4()),
                    'title': ann["title"],
                    'content': ann["content"],
                    'priority': ann["priority"],
                    'created_at': datetime.utcnow().isoformat()
                }).execute()
        
        # Create sample assignments
        sample_assignments = [
            {
                "title": "Circuit Analysis Lab Report",
                "description": "Complete the lab report for the RC circuit analysis experiment conducted in class.",
                "due_date": "2024-02-20",
                "subject": "Circuit Analysis"
            },
            {
                "title": "Digital Logic Design Project",
                "description": "Design and implement a 4-bit counter using digital logic gates.",
                "due_date": "2024-02-25",
                "subject": "Digital Logic"
            }
        ]
        
        for assign in sample_assignments:
            result = supabase.table('assignments').select('*').eq('title', assign["title"]).execute()
            if not result.data:
                supabase.table('assignments').insert({
                    'id': str(uuid.uuid4()),
                    'title': assign["title"],
                    'description': assign["description"],
                    'due_date': assign["due_date"],
                    'subject': assign["subject"],
                    'created_at': datetime.utcnow().isoformat()
                }).execute()
        
        # Create sample fund transactions
        sample_transactions = [
            {"type": "income", "amount": 500.0, "description": "Initial class fund collection", "category": "collection"},
            {"type": "expense", "amount": 50.0, "description": "Class party snacks", "category": "events"},
        ]
        
        for trans in sample_transactions:
            result = supabase.table('fund_transactions').select('*').eq('description', trans["description"]).execute()
            if not result.data:
                supabase.table('fund_transactions').insert({
                    'id': str(uuid.uuid4()),
                    'type': trans["type"],
                    'amount': trans["amount"],
                    'description': trans["description"],
                    'category': trans["category"],
                    'created_at': datetime.utcnow().isoformat()
                }).execute()
                
        print("Sample data created successfully!")
        
    except Exception as e:
        print(f"Error creating sample data: {e}")

# Authentication endpoints
@api_router.post("/auth/login")
async def login(login_data: StudentLogin):
    try:
        # Check student credentials in Supabase
        result = supabase.table('students').select('*').eq('student_id', login_data.student_id).eq('pin', login_data.pin).execute()
        
        if not result.data:
            raise HTTPException(status_code=401, detail="Invalid Student ID or PIN")
        
        student = result.data[0]
        
        # Create session token (simple implementation)
        session_token = hashlib.sha256(f"{student['student_id']}{datetime.utcnow()}".encode()).hexdigest()
        
        return {
            "message": "Login successful",
            "user": {
                "student_id": student["student_id"],
                "name": student["name"],
                "class": student["class_name"]
            },
            "session": {
                "access_token": session_token,
                "expires_at": datetime.utcnow().isoformat()
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Login error: {str(e)}")

# Students endpoints
@api_router.get("/students", response_model=List[StudentResponse])
async def get_students():
    try:
        result = supabase.table('students').select('*').execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching students: {str(e)}")

@api_router.post("/students", response_model=StudentResponse)
async def create_student(student: StudentCreate):
    try:
        pin = generate_pin(student.student_id)
        
        student_data = {
            'student_id': student.student_id,
            'name': student.name,
            'class_name': student.class_name,
            'pin': pin,
            'created_at': datetime.utcnow().isoformat()
        }
        
        result = supabase.table('students').insert(student_data).execute()
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating student: {str(e)}")

# Announcements endpoints
@api_router.get("/announcements", response_model=List[AnnouncementResponse])
async def get_announcements(limit: int = None):
    try:
        query = supabase.table('announcements').select('*').order('created_at', desc=True)
        if limit:
            query = query.limit(limit)
        result = query.execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching announcements: {str(e)}")

@api_router.post("/announcements", response_model=AnnouncementResponse)
async def create_announcement(announcement: AnnouncementCreate):
    try:
        announcement_data = {
            'id': str(uuid.uuid4()),
            'title': announcement.title,
            'content': announcement.content,
            'priority': announcement.priority,
            'created_at': datetime.utcnow().isoformat()
        }
        
        result = supabase.table('announcements').insert(announcement_data).execute()
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating announcement: {str(e)}")

# Assignments endpoints
@api_router.get("/assignments", response_model=List[AssignmentResponse])
async def get_assignments():
    try:
        result = supabase.table('assignments').select('*').order('due_date', desc=False).execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching assignments: {str(e)}")

@api_router.post("/assignments", response_model=AssignmentResponse)
async def create_assignment(assignment: AssignmentCreate):
    try:
        assignment_data = {
            'id': str(uuid.uuid4()),
            'title': assignment.title,
            'description': assignment.description,
            'due_date': assignment.due_date,
            'subject': assignment.subject,
            'created_at': datetime.utcnow().isoformat()
        }
        
        result = supabase.table('assignments').insert(assignment_data).execute()
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating assignment: {str(e)}")

# Funds endpoints
@api_router.get("/funds/transactions", response_model=List[FundTransactionResponse])
async def get_fund_transactions():
    try:
        result = supabase.table('fund_transactions').select('*').order('created_at', desc=True).execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching fund transactions: {str(e)}")

@api_router.get("/funds/balance")
async def get_fund_balance():
    try:
        result = supabase.table('fund_transactions').select('*').execute()
        
        balance = 0.0
        for transaction in result.data:
            if transaction['type'] == 'income':
                balance += transaction['amount']
            elif transaction['type'] == 'expense':
                balance -= transaction['amount']
        
        return {"balance": balance}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating balance: {str(e)}")

@api_router.post("/funds/transactions", response_model=FundTransactionResponse)
async def create_fund_transaction(transaction: FundTransactionCreate):
    try:
        transaction_data = {
            'id': str(uuid.uuid4()),
            'type': transaction.type,
            'amount': transaction.amount,
            'description': transaction.description,
            'category': transaction.category,
            'created_at': datetime.utcnow().isoformat()
        }
        
        result = supabase.table('fund_transactions').insert(transaction_data).execute()
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating fund transaction: {str(e)}")

# Attendance endpoints
@api_router.get("/attendance", response_model=List[AttendanceResponse])
async def get_attendance(student_id: str = None, date: str = None):
    try:
        query = supabase.table('attendance').select('*')
        
        if student_id:
            query = query.eq('student_id', student_id)
        if date:
            query = query.eq('date', date)
            
        result = query.order('created_at', desc=True).execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching attendance: {str(e)}")

@api_router.post("/attendance", response_model=AttendanceResponse)
async def create_attendance_record(attendance: AttendanceRecord):
    try:
        attendance_data = {
            'id': str(uuid.uuid4()),
            'student_id': attendance.student_id,
            'date': attendance.date,
            'status': attendance.status,
            'created_at': datetime.utcnow().isoformat()
        }
        
        result = supabase.table('attendance').insert(attendance_data).execute()
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating attendance record: {str(e)}")

# Initialize sample data on startup
@api_router.post("/init-data")
async def initialize_sample_data():
    try:
        await create_sample_data()
        return {"message": "Sample data initialized successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error initializing data: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelevel)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    logger.info("BSEE Portal API starting up...")
    # Initialize sample data on startup
    await create_sample_data()

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
    logger.info("BSEE Portal API shutting down...")