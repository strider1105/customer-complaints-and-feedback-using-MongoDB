#!/usr/bin/env python3
"""
Test script to verify MongoDB Atlas connection
"""

from complaint_service import ComplaintService
import sys

def test_connection():
    try:
        print("Testing MongoDB connection...")
        service = ComplaintService()
        
        # Test basic operations
        print("✓ Connection established")
        
        # Test database access
        complaints = service.get_all_complaints()
        print(f"✓ Database access successful - Found {len(complaints)} complaints")
        
        print("✓ All tests passed! Your MongoDB connection is working.")
        return True
        
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        print("\nTroubleshooting tips:")
        print("1. Check your internet connection")
        print("2. Verify your MongoDB Atlas cluster is running")
        print("3. Check if your IP address is whitelisted in MongoDB Atlas")
        print("4. Verify the connection string is correct")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)