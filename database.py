import json
import os
from datetime import datetime
from pathlib import Path
import uuid

class Database:
    """Database service for storing conversation history"""
    
    def __init__(self):
        self.data_dir = Path('./data')
        self.data_dir.mkdir(exist_ok=True)
        self.db_file = self.data_dir / 'conversations.json'
        self._init_db()
    
    def _init_db(self):
        """Initialize database if it doesn't exist"""
        if not self.db_file.exists():
            with open(self.db_file, 'w', encoding='utf-8') as f:
                json.dump({}, f, ensure_ascii=False, indent=2)
    
    def save_conversation(self, user_id, user_message, ai_response):
        """Save a conversation message"""
        try:
            # Load existing data
            with open(self.db_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Initialize user's conversation list if not exists
            if user_id not in data:
                data[user_id] = []
            
            # Create conversation entry
            entry = {
                'id': str(uuid.uuid4()),
                'user_message': user_message,
                'ai_response': ai_response,
                'timestamp': datetime.now().isoformat()
            }
            
            # Add to user's conversation history
            data[user_id].append(entry)
            
            # Save back to file
            with open(self.db_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving conversation: {e}")
            return False
    
    def get_conversation_history(self, user_id):
        """Get conversation history for a user"""
        try:
            with open(self.db_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if user_id in data:
                return data[user_id]
            else:
                return []
        except Exception as e:
            print(f"Error retrieving conversation history: {e}")
            return []
    
    def delete_conversation_history(self, user_id):
        """Delete conversation history for a user"""
        try:
            with open(self.db_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if user_id in data:
                del data[user_id]
                
                with open(self.db_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                
                return True
            else:
                return False
        except Exception as e:
            print(f"Error deleting conversation history: {e}")
            return False
    
    def get_all_users(self):
        """Get all users with conversation history"""
        try:
            with open(self.db_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return list(data.keys())
        except Exception as e:
            print(f"Error retrieving users: {e}")
            return []
    
    def clear_all_data(self):
        """Clear all data (for testing purposes)"""
        try:
            with open(self.db_file, 'w', encoding='utf-8') as f:
                json.dump({}, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Error clearing data: {e}")
            return False


# Optional: MongoDB implementation for production use
class MongoDBDatabase:
    """MongoDB implementation for storing conversation history"""
    
    def __init__(self):
        try:
            from pymongo import MongoClient
            uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/line_chatbot')
            self.client = MongoClient(uri)
            self.db = self.client.line_chatbot
            self.conversations = self.db.conversations
            self.conversations.create_index('user_id')
            print("MongoDB connected successfully")
        except Exception as e:
            print(f"Error connecting to MongoDB: {e}")
            self.db = None
    
    def save_conversation(self, user_id, user_message, ai_response):
        """Save a conversation message to MongoDB"""
        try:
            entry = {
                'id': str(uuid.uuid4()),
                'user_id': user_id,
                'user_message': user_message,
                'ai_response': ai_response,
                'timestamp': datetime.now()
            }
            self.conversations.insert_one(entry)
            return True
        except Exception as e:
            print(f"Error saving to MongoDB: {e}")
            return False
    
    def get_conversation_history(self, user_id):
        """Get conversation history for a user from MongoDB"""
        try:
            history = list(self.conversations.find({'user_id': user_id}).sort('timestamp', 1))
            # Convert ObjectId to string
            for entry in history:
                entry['_id'] = str(entry['_id'])
            return history
        except Exception as e:
            print(f"Error retrieving from MongoDB: {e}")
            return []
    
    def delete_conversation_history(self, user_id):
        """Delete conversation history for a user from MongoDB"""
        try:
            result = self.conversations.delete_many({'user_id': user_id})
            return result.deleted_count > 0
        except Exception as e:
            print(f"Error deleting from MongoDB: {e}")
            return False
