from flask import Flask, request, jsonify
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage
import os
from datetime import datetime
from dotenv import load_dotenv
import json
from pathlib import Path
import uuid
from ai_service import AIService
from database import Database

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Initialize LINE Bot
LINE_CHANNEL_ACCESS_TOKEN = os.getenv('LINE_CHANNEL_ACCESS_TOKEN')
LINE_CHANNEL_SECRET = os.getenv('LINE_CHANNEL_SECRET')

if not LINE_CHANNEL_ACCESS_TOKEN or not LINE_CHANNEL_SECRET:
    raise ValueError("LINE_CHANNEL_ACCESS_TOKEN and LINE_CHANNEL_SECRET must be set in .env file")

line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

# Initialize AI Service and Database
ai_service = AIService()
db = Database()

# Store user conversation history in memory
user_conversations = {}

@app.route("/callback", methods=['POST'])
def callback():
    """Handle LINE webhook callback"""
    signature = request.headers.get('X-Line-Signature', '')
    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        print("Invalid signature. Please check your channel access token/channel secret.")
        return 'Bad Request', 400
    except Exception as e:
        print(f"Error handling webhook: {e}")
        return 'Internal Server Error', 500

    return 'OK', 200

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    """Handle text messages from LINE"""
    user_id = event.source.user_id
    user_message = event.message.text
    
    try:
        # Get or create conversation history for this user
        if user_id not in user_conversations:
            user_conversations[user_id] = []
        
        # Get AI response with context memory
        ai_response = ai_service.get_response(
            user_message, 
            user_conversations[user_id]
        )
        
        # Store in conversation history
        conversation_entry = {
            'id': str(uuid.uuid4()),
            'user_id': user_id,
            'user_message': user_message,
            'ai_response': ai_response,
            'timestamp': datetime.now().isoformat(),
            'role': 'user'
        }
        
        user_conversations[user_id].append({
            'role': 'user',
            'content': user_message
        })
        user_conversations[user_id].append({
            'role': 'assistant',
            'content': ai_response
        })
        
        # Save to database
        db.save_conversation(user_id, conversation_entry['user_message'], ai_response)
        
        # Send reply back to LINE
        reply_message = TextSendMessage(text=ai_response)
        line_bot_api.reply_message(
            event.reply_token,
            reply_message
        )
        
    except Exception as e:
        print(f"Error in handle_message: {e}")
        error_message = TextSendMessage(text="發生錯誤，請稍後再試")
        try:
            line_bot_api.reply_message(event.reply_token, error_message)
        except:
            pass

@app.route("/health", methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'}), 200

@app.route("/history/<user_id>", methods=['GET'])
def get_history(user_id):
    """GET API to retrieve conversation history for a user"""
    try:
        history = db.get_conversation_history(user_id)
        if not history:
            return jsonify({'message': 'No history found for this user', 'data': []}), 200
        
        return jsonify({
            'user_id': user_id,
            'history': history
        }), 200
    except Exception as e:
        print(f"Error retrieving history: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/history/<user_id>", methods=['DELETE'])
def delete_history(user_id):
    """DELETE API to remove conversation history for a user"""
    try:
        result = db.delete_conversation_history(user_id)
        if result:
            # Also clear from memory if exists
            if user_id in user_conversations:
                del user_conversations[user_id]
            
            return jsonify({
                'message': 'History deleted successfully.',
                'user_id': user_id
            }), 200
        else:
            return jsonify({'message': 'No history found for this user'}), 404
    except Exception as e:
        print(f"Error deleting history: {e}")
        return jsonify({'error': str(e)}), 500

@app.route("/", methods=['GET'])
def index():
    """Welcome endpoint"""
    return jsonify({
        'message': 'LINE Chatbot with AI is running',
        'endpoints': {
            'webhook': '/callback',
            'health': '/health',
            'get_history': '/history/<user_id> (GET)',
            'delete_history': '/history/<user_id> (DELETE)'
        }
    }), 200

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5001))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)
