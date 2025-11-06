from pymongo import MongoClient
from datetime import datetime

# Connect to MongoDB Atlas (replace with your connection string)
client = MongoClient("Your MongoDB Atlas Connection String Here")

# Access your database and collection
db = client.customer_support
complaints_collection = db.complaints

def add_complaint(customer_id, issue_type, description, status='open', resolution_time=None, satisfaction_level=None):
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

    result = complaints_collection.insert_one(complaint)
    return result.inserted_id

def update_complaint_resolution(complaint_id, resolution_time, satisfaction_level):
    complaints_collection.update_one(
        {"_id": complaint_id},
        {
            "$set": {
                "resolution_time": resolution_time,
                "satisfaction_level": satisfaction_level,
                "status": "closed"
            }
        }
    )

def analyze_resolution_time_and_satisfaction():
    pipeline = [
        {"$match": {"status": "closed"}},
        {
            "$group": {
                "_id": None,
                "average_resolution_time": {"$avg": "$resolution_time"},
                "average_satisfaction": {"$avg": "$satisfaction_level"}
            }
        }
    ]

    result = list(complaints_collection.aggregate(pipeline))
    if result:
        avg_res_time = result[0]["average_resolution_time"]
        avg_satisfaction = result[0]["average_satisfaction"]
        return avg_res_time, avg_satisfaction
    else:
        return None, None

# Example usage:
complaint_id = add_complaint("cust123", "Delivery Delay", "Package arrived late")
update_complaint_resolution(complaint_id, 48, 4)  # resolution time in hours and satisfaction rating (1-5)

avg_res_time, avg_satisfaction = analyze_resolution_time_and_satisfaction()
print(f"Average Resolution Time: {avg_res_time} hours")
print(f"Average Satisfaction Level: {avg_satisfaction}")
