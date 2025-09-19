#!/usr/bin/env python3
"""
BSEE Portal Backend API Testing Suite
Tests all backend endpoints with Supabase integration
"""

import requests
import json
import sys
import os
from datetime import datetime

# Test configuration
BASE_URL = "http://localhost:8001/api"
HEADERS = {"Content-Type": "application/json"}

# Test data
SAMPLE_STUDENTS = [
    {"student_id": "BSEE2021001", "pin": "0014JK2L"},
    {"student_id": "BSEE2021002", "pin": "002M9P3Q"}
]

class BSEEPortalTester:
    def __init__(self):
        self.session_token = None
        self.test_results = []
        self.failed_tests = []
        
    def log_test(self, test_name, success, message, response_data=None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        if response_data:
            result["response"] = response_data
            
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}: {message}")
        
        if not success:
            self.failed_tests.append(test_name)
    
    def test_health_check(self):
        """Test if backend is accessible"""
        try:
            response = requests.get(f"{BASE_URL.replace('/api', '')}/docs", timeout=10)
            if response.status_code == 200:
                self.log_test("Backend Health Check", True, "Backend is accessible")
                return True
            else:
                self.log_test("Backend Health Check", False, f"Backend returned status {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Backend Health Check", False, f"Cannot connect to backend: {str(e)}")
            return False
    
    def test_initialize_sample_data(self):
        """Initialize sample data in Supabase"""
        try:
            response = requests.post(f"{BASE_URL}/init-data", headers=HEADERS, timeout=30)
            if response.status_code == 200:
                self.log_test("Initialize Sample Data", True, "Sample data initialized successfully")
                return True
            else:
                self.log_test("Initialize Sample Data", False, f"Failed to initialize data: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            self.log_test("Initialize Sample Data", False, f"Error initializing data: {str(e)}")
            return False
    
    def test_student_authentication(self):
        """Test student login endpoint"""
        print("\n=== Testing Student Authentication ===")
        
        # Test with sample credentials
        for student in SAMPLE_STUDENTS:
            try:
                login_data = {
                    "student_id": student["student_id"],
                    "pin": student["pin"]
                }
                
                response = requests.post(f"{BASE_URL}/auth/login", 
                                       json=login_data, 
                                       headers=HEADERS, 
                                       timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if "user" in data and "session" in data:
                        self.session_token = data["session"]["access_token"]
                        self.log_test(f"Login {student['student_id']}", True, 
                                    f"Login successful for {data['user']['name']}", data)
                    else:
                        self.log_test(f"Login {student['student_id']}", False, 
                                    "Login response missing required fields")
                elif response.status_code == 401:
                    self.log_test(f"Login {student['student_id']}", False, 
                                "Invalid credentials - PIN might be different than expected")
                else:
                    self.log_test(f"Login {student['student_id']}", False, 
                                f"Login failed: {response.status_code} - {response.text}")
                    
            except Exception as e:
                self.log_test(f"Login {student['student_id']}", False, f"Login error: {str(e)}")
        
        # Test invalid credentials
        try:
            invalid_login = {
                "student_id": "INVALID001",
                "pin": "WRONGPIN"
            }
            
            response = requests.post(f"{BASE_URL}/auth/login", 
                                   json=invalid_login, 
                                   headers=HEADERS, 
                                   timeout=10)
            
            if response.status_code == 401:
                self.log_test("Invalid Login Test", True, "Correctly rejected invalid credentials")
            else:
                self.log_test("Invalid Login Test", False, 
                            f"Should have returned 401, got {response.status_code}")
                
        except Exception as e:
            self.log_test("Invalid Login Test", False, f"Error testing invalid login: {str(e)}")
    
    def test_students_endpoint(self):
        """Test students CRUD endpoints"""
        print("\n=== Testing Students Endpoints ===")
        
        # Test GET students
        try:
            response = requests.get(f"{BASE_URL}/students", headers=HEADERS, timeout=10)
            
            if response.status_code == 200:
                students = response.json()
                if isinstance(students, list) and len(students) > 0:
                    self.log_test("Get Students", True, 
                                f"Retrieved {len(students)} students", students[:2])
                else:
                    self.log_test("Get Students", False, "No students found or invalid response format")
            else:
                self.log_test("Get Students", False, 
                            f"Failed to get students: {response.status_code} - {response.text}")
                
        except Exception as e:
            self.log_test("Get Students", False, f"Error getting students: {str(e)}")
    
    def test_announcements_endpoint(self):
        """Test announcements CRUD endpoints"""
        print("\n=== Testing Announcements Endpoints ===")
        
        # Test GET announcements
        try:
            response = requests.get(f"{BASE_URL}/announcements", headers=HEADERS, timeout=10)
            
            if response.status_code == 200:
                announcements = response.json()
                if isinstance(announcements, list):
                    self.log_test("Get Announcements", True, 
                                f"Retrieved {len(announcements)} announcements", 
                                announcements[:2] if announcements else [])
                else:
                    self.log_test("Get Announcements", False, "Invalid response format")
            else:
                self.log_test("Get Announcements", False, 
                            f"Failed to get announcements: {response.status_code} - {response.text}")
                
        except Exception as e:
            self.log_test("Get Announcements", False, f"Error getting announcements: {str(e)}")
        
        # Test POST announcement
        try:
            new_announcement = {
                "title": "Test Announcement",
                "content": "This is a test announcement for API testing",
                "priority": "high"
            }
            
            response = requests.post(f"{BASE_URL}/announcements", 
                                   json=new_announcement, 
                                   headers=HEADERS, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "title" in data:
                    self.log_test("Create Announcement", True, 
                                f"Created announcement: {data['title']}", data)
                else:
                    self.log_test("Create Announcement", False, "Response missing required fields")
            else:
                self.log_test("Create Announcement", False, 
                            f"Failed to create announcement: {response.status_code} - {response.text}")
                
        except Exception as e:
            self.log_test("Create Announcement", False, f"Error creating announcement: {str(e)}")
    
    def test_assignments_endpoint(self):
        """Test assignments CRUD endpoints"""
        print("\n=== Testing Assignments Endpoints ===")
        
        # Test GET assignments
        try:
            response = requests.get(f"{BASE_URL}/assignments", headers=HEADERS, timeout=10)
            
            if response.status_code == 200:
                assignments = response.json()
                if isinstance(assignments, list):
                    self.log_test("Get Assignments", True, 
                                f"Retrieved {len(assignments)} assignments", 
                                assignments[:2] if assignments else [])
                else:
                    self.log_test("Get Assignments", False, "Invalid response format")
            else:
                self.log_test("Get Assignments", False, 
                            f"Failed to get assignments: {response.status_code} - {response.text}")
                
        except Exception as e:
            self.log_test("Get Assignments", False, f"Error getting assignments: {str(e)}")
        
        # Test POST assignment
        try:
            new_assignment = {
                "title": "Test Assignment",
                "description": "This is a test assignment for API testing",
                "due_date": "2024-03-01",
                "subject": "Software Testing"
            }
            
            response = requests.post(f"{BASE_URL}/assignments", 
                                   json=new_assignment, 
                                   headers=HEADERS, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "title" in data:
                    self.log_test("Create Assignment", True, 
                                f"Created assignment: {data['title']}", data)
                else:
                    self.log_test("Create Assignment", False, "Response missing required fields")
            else:
                self.log_test("Create Assignment", False, 
                            f"Failed to create assignment: {response.status_code} - {response.text}")
                
        except Exception as e:
            self.log_test("Create Assignment", False, f"Error creating assignment: {str(e)}")
    
    def test_funds_endpoints(self):
        """Test funds endpoints"""
        print("\n=== Testing Funds Endpoints ===")
        
        # Test GET fund transactions
        try:
            response = requests.get(f"{BASE_URL}/funds/transactions", headers=HEADERS, timeout=10)
            
            if response.status_code == 200:
                transactions = response.json()
                if isinstance(transactions, list):
                    self.log_test("Get Fund Transactions", True, 
                                f"Retrieved {len(transactions)} transactions", 
                                transactions[:2] if transactions else [])
                else:
                    self.log_test("Get Fund Transactions", False, "Invalid response format")
            else:
                self.log_test("Get Fund Transactions", False, 
                            f"Failed to get transactions: {response.status_code} - {response.text}")
                
        except Exception as e:
            self.log_test("Get Fund Transactions", False, f"Error getting transactions: {str(e)}")
        
        # Test GET fund balance
        try:
            response = requests.get(f"{BASE_URL}/funds/balance", headers=HEADERS, timeout=10)
            
            if response.status_code == 200:
                balance_data = response.json()
                if "balance" in balance_data:
                    self.log_test("Get Fund Balance", True, 
                                f"Current balance: ${balance_data['balance']}", balance_data)
                else:
                    self.log_test("Get Fund Balance", False, "Response missing balance field")
            else:
                self.log_test("Get Fund Balance", False, 
                            f"Failed to get balance: {response.status_code} - {response.text}")
                
        except Exception as e:
            self.log_test("Get Fund Balance", False, f"Error getting balance: {str(e)}")
        
        # Test POST fund transaction
        try:
            new_transaction = {
                "type": "income",
                "amount": 25.0,
                "description": "Test transaction for API testing",
                "category": "testing"
            }
            
            response = requests.post(f"{BASE_URL}/funds/transactions", 
                                   json=new_transaction, 
                                   headers=HEADERS, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "amount" in data:
                    self.log_test("Create Fund Transaction", True, 
                                f"Created transaction: ${data['amount']}", data)
                else:
                    self.log_test("Create Fund Transaction", False, "Response missing required fields")
            else:
                self.log_test("Create Fund Transaction", False, 
                            f"Failed to create transaction: {response.status_code} - {response.text}")
                
        except Exception as e:
            self.log_test("Create Fund Transaction", False, f"Error creating transaction: {str(e)}")
    
    def test_attendance_endpoint(self):
        """Test attendance endpoints"""
        print("\n=== Testing Attendance Endpoints ===")
        
        # Test GET attendance
        try:
            response = requests.get(f"{BASE_URL}/attendance", headers=HEADERS, timeout=10)
            
            if response.status_code == 200:
                attendance = response.json()
                if isinstance(attendance, list):
                    self.log_test("Get Attendance", True, 
                                f"Retrieved {len(attendance)} attendance records", 
                                attendance[:2] if attendance else [])
                else:
                    self.log_test("Get Attendance", False, "Invalid response format")
            else:
                self.log_test("Get Attendance", False, 
                            f"Failed to get attendance: {response.status_code} - {response.text}")
                
        except Exception as e:
            self.log_test("Get Attendance", False, f"Error getting attendance: {str(e)}")
        
        # Test POST attendance record
        try:
            new_attendance = {
                "student_id": "BSEE2021001",
                "date": "2024-02-15",
                "status": "present"
            }
            
            response = requests.post(f"{BASE_URL}/attendance", 
                                   json=new_attendance, 
                                   headers=HEADERS, 
                                   timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "student_id" in data:
                    self.log_test("Create Attendance Record", True, 
                                f"Created attendance for {data['student_id']}", data)
                else:
                    self.log_test("Create Attendance Record", False, "Response missing required fields")
            else:
                self.log_test("Create Attendance Record", False, 
                            f"Failed to create attendance: {response.status_code} - {response.text}")
                
        except Exception as e:
            self.log_test("Create Attendance Record", False, f"Error creating attendance: {str(e)}")
    
    def test_cors_headers(self):
        """Test CORS configuration"""
        print("\n=== Testing CORS Configuration ===")
        
        try:
            # Test preflight request
            headers = {
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type"
            }
            
            response = requests.options(f"{BASE_URL}/students", headers=headers, timeout=10)
            
            cors_headers = response.headers
            if "Access-Control-Allow-Origin" in cors_headers:
                self.log_test("CORS Configuration", True, 
                            f"CORS properly configured: {cors_headers.get('Access-Control-Allow-Origin')}")
            else:
                self.log_test("CORS Configuration", False, "CORS headers not found")
                
        except Exception as e:
            self.log_test("CORS Configuration", False, f"Error testing CORS: {str(e)}")
    
    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting BSEE Portal Backend API Tests")
        print("=" * 50)
        
        # Check if backend is accessible
        if not self.test_health_check():
            print("❌ Backend is not accessible. Stopping tests.")
            return False
        
        # Initialize sample data first
        self.test_initialize_sample_data()
        
        # Run all endpoint tests
        self.test_student_authentication()
        self.test_students_endpoint()
        self.test_announcements_endpoint()
        self.test_assignments_endpoint()
        self.test_funds_endpoints()
        self.test_attendance_endpoint()
        self.test_cors_headers()
        
        # Print summary
        self.print_summary()
        
        return len(self.failed_tests) == 0
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 50)
        print("📊 TEST SUMMARY")
        print("=" * 50)
        
        total_tests = len(self.test_results)
        passed_tests = total_tests - len(self.failed_tests)
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {len(self.failed_tests)}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if self.failed_tests:
            print(f"\n❌ Failed Tests:")
            for test in self.failed_tests:
                print(f"  - {test}")
        else:
            print(f"\n✅ All tests passed!")
        
        print("\n" + "=" * 50)

def main():
    """Main test execution"""
    tester = BSEEPortalTester()
    success = tester.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()