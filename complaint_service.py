from pymongo import MongoClient
from datetime import datetime
from bson import ObjectId
import os
import ssl

class ComplaintService:
    def __init__(self):
        # Connect to MongoDB Atlas with SSL configuration
        connection_string = os.environ.get('MONGODB_URI', 
            "mongodb+srv://Strider_db_user:t8JIA8lMEhhFMRFq@cluster0.c0pzwc3.mongodb.net/")
        
        # Configure connection with multiple fallback approaches
        connection_attempts = [
            # Attempt 1: Standard connection with TLS
            lambda: MongoClient(
                connection_string,
                tls=True,
                tlsAllowInvalidCertificates=True,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=10000
            ),
            # Attempt 2: Legacy SSL approach
            lambda: MongoClient(
                connection_string,
                ssl=True,
                ssl_cert_reqs=ssl.CERT_NONE,
                serverSelectionTimeoutMS=5000
            ),
            # Attempt 3: Simple connection
            lambda: MongoClient(
                connection_string,
                serverSelectionTimeoutMS=5000
            )
        ]
        
        connection_established = False
        last_error = None
        
        for i, attempt in enumerate(connection_attempts, 1):
            try:
                print(f"Attempting MongoDB connection (method {i})...")
                self.client = attempt()
                # Test the connection
                self.client.admin.command('ping')
                self.db = self.client.customer_support
                self.complaints_collection = self.db.complaints
                print(f"✓ MongoDB connection successful using method {i}")
                connection_established = True
                break
            except Exception as e:
                last_error = e
                print(f"✗ Connection attempt {i} failed: {e}")
                continue
        
        if not connection_established:
            error_msg = f"Unable to connect to MongoDB after {len(connection_attempts)} attempts. Last error: {last_error}"
            print(error_msg)
            raise Exception(error_msg)

    def add_complaint(self, customer_id, issue_type, description, status='open', resolution_time=None, satisfaction_level=None):
        """Add a new complaint to the database"""
        try:
            complaint = {
                "customer_id": customer_id,
                "issue_type": issue_type,
                "description": description,
                "status": status,
                "created_at": datetime.utcnow()
            }
            if resolution_time is not None:
                complaint["resolution_time"] = resolution_time
            if satisfaction_level is not None:
                complaint["satisfaction_level"] = satisfaction_level

            result = self.complaints_collection.insert_one(complaint)
            return result.inserted_id
        except Exception as e:
            raise Exception(f"Failed to add complaint: {str(e)}")

    def get_all_complaints(self):
        """Retrieve all complaints from the database"""
        try:
            complaints = list(self.complaints_collection.find().sort("created_at", -1))
            return complaints
        except Exception as e:
            raise Exception(f"Failed to retrieve complaints: {str(e)}")

    def get_complaint_by_id(self, complaint_id):
        """Retrieve a specific complaint by ID"""
        try:
            complaint = self.complaints_collection.find_one({"_id": ObjectId(complaint_id)})
            return complaint
        except Exception as e:
            raise Exception(f"Failed to retrieve complaint: {str(e)}")

    def update_complaint_resolution(self, complaint_id, resolution_time, satisfaction_level):
        """Update complaint with resolution details"""
        try:
            result = self.complaints_collection.update_one(
                {"_id": ObjectId(complaint_id)},
                {
                    "$set": {
                        "resolution_time": resolution_time,
                        "satisfaction_level": satisfaction_level,
                        "status": "closed",
                        "resolved_at": datetime.utcnow()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            raise Exception(f"Failed to update complaint: {str(e)}")

    def analyze_resolution_time_and_satisfaction(self):
        """Calculate average resolution time and satisfaction level"""
        try:
            pipeline = [
                {"$match": {"status": "closed"}},
                {
                    "$group": {
                        "_id": None,
                        "average_resolution_time": {"$avg": "$resolution_time"},
                        "average_satisfaction": {"$avg": "$satisfaction_level"},
                        "total_closed_complaints": {"$sum": 1}
                    }
                }
            ]

            result = list(self.complaints_collection.aggregate(pipeline))
            if result:
                return {
                    "avg_resolution_time": result[0]["average_resolution_time"],
                    "avg_satisfaction": result[0]["average_satisfaction"],
                    "total_closed": result[0]["total_closed_complaints"]
                }
            else:
                return {
                    "avg_resolution_time": None,
                    "avg_satisfaction": None,
                    "total_closed": 0
                }
        except Exception as e:
            raise Exception(f"Failed to analyze complaints: {str(e)}")

    def validate_complaint_data(self, customer_id, issue_type, description):
        """Validate complaint input data"""
        errors = []
        
        if not customer_id or not customer_id.strip():
            errors.append("Customer ID is required")
        
        if not issue_type or not issue_type.strip():
            errors.append("Issue type is required")
        
        if not description or not description.strip():
            errors.append("Description is required")
        elif len(description.strip()) < 10:
            errors.append("Description must be at least 10 characters long")
        
        return errors