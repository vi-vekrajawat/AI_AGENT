"""Mock LLM implementation for testing without actual API calls"""
from typing import Optional, Dict, Any, List
import json
from datetime import datetime, timedelta

class UserMessage:
    """Mock UserMessage class"""
    def __init__(self, text: str):
        self.text = text

class LlmChat:
    """Mock LLM Chat class that simulates AI responses"""
    
    def __init__(self, api_key: Optional[str] = None, session_id: str = "", system_message: str = ""):
        self.api_key = api_key
        self.session_id = session_id
        self.system_message = system_message
        self.model = "mock-model"
        
    def with_model(self, provider: str, model_name: str):
        """Set the model provider and name"""
        self.model = model_name
        return self
    
    async def send_message(self, message: UserMessage) -> str:
        """Mock message sending - returns simulated AI response"""
        text = message.text.lower()
        
        # Simulate different responses based on input
        if "email" in text or "send" in text and "mail" in text:
            return self._mock_email_response(text)
        elif "calendar" in text or "event" in text or "meeting" in text:
            return self._mock_calendar_response(text)
        elif "whatsapp" in text or "message" in text and ("phone" in text or "number" in text):
            return self._mock_whatsapp_response(text)
        elif "memory" in text or "remember" in text or "analyze" in text:
            return self._mock_memory_response(text)
        else:
            return self._mock_generic_response(text)
    
    def _mock_email_response(self, text: str) -> str:
        """Mock email-related response"""
        if "read" in text or "inbox" in text or "check" in text:
            return json.dumps({
                "intent": "read_emails",
                "function": "read_inbox",
                "parameters": {},
                "confidence": 0.95,
                "message": "I'll check your inbox for you."
            })
        else:
            return json.dumps({
                "intent": "send_email",
                "function": "send_email",
                "parameters": {
                    "recipient": "user@example.com",
                    "subject": "Test Email",
                    "body": "This is a test message"
                },
                "confidence": 0.85,
                "message": "I'll send an email for you."
            })
    
    def _mock_calendar_response(self, text: str) -> str:
        """Mock calendar-related response"""
        if "list" in text or "upcoming" in text or "show" in text:
            return json.dumps({
                "intent": "list_events",
                "function": "list_events",
                "parameters": {},
                "confidence": 0.95,
                "message": "I'll show you your upcoming events."
            })
        else:
            tomorrow = (datetime.now() + timedelta(days=1)).isoformat()
            tomorrow_end = (datetime.now() + timedelta(days=1, hours=1)).isoformat()
            return json.dumps({
                "intent": "create_event",
                "function": "create_event",
                "parameters": {
                    "title": "Meeting",
                    "start_time": tomorrow,
                    "end_time": tomorrow_end,
                    "description": "Scheduled meeting"
                },
                "confidence": 0.80,
                "message": "I'll create a calendar event for you."
            })
    
    def _mock_whatsapp_response(self, text: str) -> str:
        """Mock WhatsApp-related response"""
        return json.dumps({
            "intent": "send_whatsapp",
            "function": "send_message",
            "parameters": {
                "phone_number": "+1234567890",
                "message": "Hello, this is a test message from AI Agent"
            },
            "confidence": 0.88,
            "message": "I'll send a WhatsApp message for you."
        })
    
    def _mock_memory_response(self, text: str) -> str:
        """Mock memory analysis response"""
        return json.dumps({
            "key_information": "User is asking about memory analysis",
            "category": "preference",
            "relevance": "high",
            "analysis": "This interaction shows interest in AI memory capabilities"
        })
    
    def _mock_generic_response(self, text: str) -> str:
        """Mock generic response"""
        return json.dumps({
            "intent": "general_query",
            "message": f"I received your message: '{text}'. How can I help?",
            "confidence": 0.70
        })
