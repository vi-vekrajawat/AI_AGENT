from agents.tools.base_tool import BaseTool
from typing import Dict, Any, Optional, List
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from email.mime.text import MIMEText
import base64
import os

class GmailTool(BaseTool):
    def __init__(self, user_tokens: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="gmail",
            description="Send and read emails using Gmail. Can send emails to any recipient and read inbox messages."
        )
        self.user_tokens = user_tokens
        self.service = None
        if user_tokens:
            self._build_service()
    
    def _build_service(self):
        """Build Gmail service with user tokens"""
        try:
            if not self.user_tokens:
                return None
            
            creds = Credentials(
                token=self.user_tokens.get('access_token'),
                refresh_token=self.user_tokens.get('refresh_token'),
                token_uri="https://oauth2.googleapis.com/token",
                client_id=os.environ.get('GOOGLE_CLIENT_ID'),
                client_secret=os.environ.get('GOOGLE_CLIENT_SECRET')
            )
            
            # Refresh if expired
            if creds.expired and creds.refresh_token:
                creds.refresh(Request())
                # Update tokens
                self.user_tokens['access_token'] = creds.token
            
            self.service = build('gmail', 'v1', credentials=creds)
            self.connected = True
            return self.service
        except Exception as e:
            print(f"Error building Gmail service: {e}")
            self.connected = False
            return None
    
    async def execute(self, function: str, **kwargs) -> Dict[str, Any]:
        """Execute Gmail functions"""
        if function == "send_email":
            return await self.send_email(**kwargs)
        elif function == "read_inbox":
            return await self.read_inbox(**kwargs)
        elif function == "search_emails":
            return await self.search_emails(**kwargs)
        else:
            return {"error": f"Unknown function: {function}"}
    
    async def send_email(self, to: List[str], subject: str, body: str, cc: Optional[List[str]] = None, bcc: Optional[List[str]] = None) -> Dict[str, Any]:
        """Send an email via Gmail"""
        try:
            if not self.service:
                self._build_service()
            
            if not self.service:
                return {"error": "Gmail not connected. Please authenticate first."}
            
            message = MIMEText(body)
            message['to'] = ', '.join(to)
            message['subject'] = subject
            if cc:
                message['cc'] = ', '.join(cc)
            if bcc:
                message['bcc'] = ', '.join(bcc)
            
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            send_message = self.service.users().messages().send(
                userId='me',
                body={'raw': raw_message}
            ).execute()
            
            return {
                "success": True,
                "message_id": send_message['id'],
                "message": f"Email sent successfully to {', '.join(to)}"
            }
        except HttpError as error:
            return {"error": f"Gmail API error: {error}"}
        except Exception as e:
            return {"error": f"Failed to send email: {str(e)}"}
    
    async def read_inbox(self, max_results: int = 10, query: str = "") -> Dict[str, Any]:
        """Read emails from inbox"""
        try:
            if not self.service:
                self._build_service()
            
            if not self.service:
                return {"error": "Gmail not connected. Please authenticate first."}
            
            results = self.service.users().messages().list(
                userId='me',
                maxResults=max_results,
                q=query if query else 'in:inbox'
            ).execute()
            
            messages = results.get('messages', [])
            
            if not messages:
                return {"success": True, "emails": [], "message": "No messages found"}
            
            emails = []
            for msg in messages[:max_results]:
                msg_data = self.service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='full'
                ).execute()
                
                headers = msg_data['payload']['headers']
                email_data = {
                    'id': msg_data['id'],
                    'snippet': msg_data.get('snippet', ''),
                }
                
                for header in headers:
                    if header['name'] == 'Subject':
                        email_data['subject'] = header['value']
                    elif header['name'] == 'From':
                        email_data['from'] = header['value']
                    elif header['name'] == 'Date':
                        email_data['date'] = header['value']
                
                emails.append(email_data)
            
            return {
                "success": True,
                "emails": emails,
                "count": len(emails)
            }
        except HttpError as error:
            return {"error": f"Gmail API error: {error}"}
        except Exception as e:
            return {"error": f"Failed to read inbox: {str(e)}"}
    
    async def search_emails(self, query: str, max_results: int = 10) -> Dict[str, Any]:
        """Search emails with query"""
        return await self.read_inbox(max_results=max_results, query=query)
    
    async def check_connection(self) -> bool:
        """Check if Gmail is connected"""
        try:
            if not self.service:
                self._build_service()
            
            if self.service:
                # Try to get profile to verify connection
                profile = self.service.users().getProfile(userId='me').execute()
                self.connected = True
                return True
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
                    "enum": ["send_email", "read_inbox", "search_emails"],
                    "description": "The Gmail function to execute"
                },
                "to": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Email recipients (for send_email)"
                },
                "subject": {
                    "type": "string",
                    "description": "Email subject (for send_email)"
                },
                "body": {
                    "type": "string",
                    "description": "Email body content (for send_email)"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of emails to retrieve (for read_inbox/search_emails)"
                },
                "query": {
                    "type": "string",
                    "description": "Search query (for search_emails)"
                }
            },
            "required": ["function"]
        }