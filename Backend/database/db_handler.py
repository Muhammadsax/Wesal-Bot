# database/db_handler.py
from pymongo import MongoClient
from datetime import datetime, timedelta

# Configuration for MongoDB
MONGO_URI = "mongodb://localhost:27017/"  # Replace with your MongoDB URI if different
DB_NAME = "wesal_bot_db"
COLLECTION_NAME = "users"

class DBHandler:
    def __init__(self):
        self.client = MongoClient(MONGO_URI)
        self.db = self.client[DB_NAME]
        self.users_collection = self.db[COLLECTION_NAME]
        # Ensure unique index on user_id
        self.users_collection.create_index("user_id", unique=True)

    def save_user(self, user_id: int, username: str, track: str, start_date: datetime):
        """
        Saves a new user or updates an existing one with initial data.
        """
        user_data = {
            "user_id": user_id,
            "username": username,
            "track": track,
            "status": "active",  # Default status
            "start_date": start_date,
            "current_day": 1,    # Start at day 1
            "last_daily_message_sent": None, # To track when the last daily message was sent
            "last_nightly_evaluation_sent": None, # To track when the last nightly evaluation was sent
            "evaluation_responses": [] # To store user evaluation responses
        }
        # Use upsert to insert if not exists, or update if exists
        self.users_collection.update_one(
            {"user_id": user_id},
            {"$set": user_data},
            upsert=True
        )
        print(f"User {username} ({user_id}) saved/updated with track: {track}")

    def get_user(self, user_id: int):
        """
        Retrieves user data by user_id.
        """
        return self.users_collection.find_one({"user_id": user_id})

    def update_user(self, user_id: int, **kwargs):
        """
        Updates specific fields for a user.
        """
        self.users_collection.update_one(
            {"user_id": user_id},
            {"$set": kwargs}
        )
        print(f"User {user_id} updated with: {kwargs}")

    def get_all_active_users(self):
        """
        Fetches all users with status 'active'.
        """
        return list(self.users_collection.find({"status": "active"}))

    def increment_user_day(self, user_id: int):
        """
        Increments current_day for a user, capping at 7.
        """
        user = self.get_user(user_id)
        if user and user.get("status") == "active":
            current_day = user.get("current_day", 0)
            if current_day < 7:
                self.users_collection.update_one(
                    {"user_id": user_id},
                    {"$inc": {"current_day": 1}}
                )
                print(f"User {user_id} current_day incremented to {current_day + 1}")
                return current_day + 1
            else:
                print(f"User {user_id} already at max day (7).")
                return 7
        return None

    def add_evaluation_response(self, user_id: int, response_type: str):
        """
        Adds a nightly evaluation response to the user's history.
        """
        self.users_collection.update_one(
            {"user_id": user_id},
            {"$push": {
                "evaluation_responses": {
                    "timestamp": datetime.now(),
                    "response": response_type
                }
            }}
        )
        print(f"Added evaluation '{response_type}' for user {user_id}")

    def set_user_inactive(self, user_id: int):
        """
        Sets a user's status to 'inactive'.
        """
        self.users_collection.update_one(
            {"user_id": user_id},
            {"$set": {"status": "inactive"}}
        )
        print(f"User {user_id} set to inactive.")

# Initialize the DB handler
db_handler = DBHandler()