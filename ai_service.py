import os
from dotenv import load_dotenv

load_dotenv()

class AIService:
    """AI Service for handling conversations with Gemini or OpenAI"""
    
    # 系統 Prompt - 決定機器人的性格和行為
    SYSTEM_PROMPT = """你是一個友善、有幫助的 AI 聊天機器人。
請遵循以下指導原則：
1. 總是用繁體中文回應
2. 保持友善和尊重的態度
3. 如果你不知道答案，請誠實地說出來
4. 提供簡潔清楚的回答
5. 記住對話歷史，並根據上下文做出回應"""
    
    def __init__(self):
        self.ai_provider = self.detect_provider()
        self.initialize_client()
    
    def detect_provider(self):
        """Detect which AI provider to use"""
        gemini_key = os.getenv('GEMINI_API_KEY')
        openai_key = os.getenv('OPENAI_API_KEY')
        
        if gemini_key and gemini_key != 'your_gemini_api_key_here':
            return 'gemini'
        elif openai_key and openai_key != 'your_openai_api_key_here':
            return 'openai'
        else:
            print("Warning: No valid AI API key configured. Using mock responses.")
            return 'mock'
    
    def initialize_client(self):
        """Initialize the AI client based on provider"""
        if self.ai_provider == 'gemini':
            try:
                import google.generativeai as genai
                api_key = os.getenv('GEMINI_API_KEY')
                genai.configure(api_key=api_key)
                self.client = genai.GenerativeModel('gemini-2.5-flash')
                self.chat_history = []
                print("Gemini API initialized successfully")
            except Exception as e:
                print(f"Error initializing Gemini: {e}")
                self.ai_provider = 'mock'
        
        elif self.ai_provider == 'openai':
            try:
                from openai import OpenAI
                api_key = os.getenv('OPENAI_API_KEY')
                self.client = OpenAI(api_key=api_key)
                print("OpenAI API initialized successfully")
            except Exception as e:
                print(f"Error initializing OpenAI: {e}")
                self.ai_provider = 'mock'
    
    def get_response(self, user_message, conversation_history):
        """Get AI response based on configured provider"""
        try:
            if self.ai_provider == 'gemini':
                return self._get_gemini_response(user_message, conversation_history)
            elif self.ai_provider == 'openai':
                return self._get_openai_response(user_message, conversation_history)
            else:
                return self._get_mock_response(user_message)
        except Exception as e:
            print(f"Error getting AI response: {e}")
            return "抱歉，我暫時無法回應。請稍後再試。"
    
    def _get_gemini_response(self, user_message, conversation_history):
        """Get response from Gemini API"""
        try:
            # Build conversation context with system prompt
            messages = [f"system: {self.SYSTEM_PROMPT}\n"]
            for msg in conversation_history[-10:]:  # Keep last 10 messages for context
                role = "user" if msg.get('role') == 'user' else "assistant"
                messages.append(f"{role}: {msg.get('content', '')}")
            
            messages.append(f"user: {user_message}")
            context = "\n".join(messages)
            
            response = self.client.generate_content(context)
            return response.text
        except Exception as e:
            print(f"Gemini API error: {e}")
            return "使用 Gemini API 時發生錯誤。"
    
    def _get_openai_response(self, user_message, conversation_history):
        """Get response from OpenAI API"""
        try:
            # Build messages for OpenAI with system prompt
            messages = [
                {
                    'role': 'system',
                    'content': self.SYSTEM_PROMPT
                }
            ]
            
            # Add conversation history (last 10 messages)
            for msg in conversation_history[-10:]:
                messages.append({
                    'role': msg.get('role', 'user'),
                    'content': msg.get('content', '')
                })
            
            # Add current message
            messages.append({
                'role': 'user',
                'content': user_message
            })
            
            response = self.client.chat.completions.create(
                model=os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo'),
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return "使用 OpenAI API 時發生錯誤。"
    
    def _get_mock_response(self, user_message):
        """Get mock response when no AI provider is configured"""
        # Simple keyword-based mock responses
        message = user_message.lower()
        
        responses = {
            '你好': '你好！很高興認識你。有什麼我可以幫助的嗎？',
            '你是誰': '我是一個 AI 聊天機器人，由 LINE Bot SDK 和生成式 AI 驅動。',
            '天氣': '我無法查看實時天氣，但你可以查看天氣應用程式。',
            '幫助': '我可以與你聊天和回答問題。請試著問我任何問題！',
            '時間': f'現在的時間是：{self._get_current_time()}',
        }
        
        for key, response in responses.items():
            if key in message:
                return response
        
        return f"你說：{user_message}。抱歉，我的 AI 功能還未配置。請在 .env 文件中設置 GEMINI_API_KEY 或 OPENAI_API_KEY。"
    
    def _get_current_time(self):
        """Get current time"""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
