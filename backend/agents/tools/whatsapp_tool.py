from agents.tools.base_tool import BaseTool
from typing import Dict, Any
import httpx
import os

class WhatsAppTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="whatsapp",
            description="Send WhatsApp messages to any phone number."
        )
        self.service_url = os.environ.get('WHATSAPP_SERVICE_URL', 'http://localhost:3001')
    
    async def execute(self, function: str, **kwargs) -> Dict[str, Any]:
        """Execute WhatsApp functions"""
        if function == "send_message":
            return await self.send_message(**kwargs)
        else:
            return {"error": f"Unknown function: {function}"}
    
    async def send_message(self, phone_number: str, message: str) -> Dict[str, Any]:
        """Send a WhatsApp message"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.service_url}/send",
                    json={
                        "phone_number": phone_number,
                        "message": message
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return {
                        "success": True,
                        "message": f"WhatsApp message sent to {phone_number}"
                    }
                else:
                    return {
                        "error": f"Failed to send message: {response.text}"
                    }
        except httpx.ConnectError:
            return {
                "error": "WhatsApp service not running. Please start the WhatsApp service first."
            }
        except Exception as e:
            return {"error": f"Failed to send WhatsApp message: {str(e)}"}
    
    async def check_connection(self) -> bool:
        """Check if WhatsApp service is connected"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.service_url}/status",
                    timeout=5.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    self.connected = data.get('connected', False)
                    return self.connected
                return False
        except:
            self.connected = False
            return False
    
    def get_parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "function": {
                    "type": "string",
                    "enum": ["send_message"],
                    "description": "The WhatsApp function to execute"
                },
                "phone_number": {
                    "type": "string",
                    "description": "Phone number with country code (e.g., +1234567890)"
                },
                "message": {
                    "type": "string",
                    "description": "Message to send"
                }
            },
            "required": ["function", "phone_number", "message"]
        }