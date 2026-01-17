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
            return self.send_email(**kwargs)
        elif function == "read_inbox":
            return self.read_inbox(**kwargs)
        elif function == "search_emails":
            return self.search_emails(**kwargs)
        else:
            return {"error": f"Unknown function: {function}"}
    
    def send_email(self, to: List[str], subject: str, body: str, cc: Optional[List[str]] = None, bcc: Optional[List[str]] = None) -> Dict[str, Any]:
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
    
    def read_inbox(self, max_results: int = 50, page_token: Optional[str] = None, query: str = "") -> Dict[str, Any]:
        """Read emails from inbox with pagination
        
        Args:
            max_results: Number of results per page (max 100)
            page_token: Token for pagination from previous request
            query: Gmail search query (default: inbox)
            
        Returns:
            {
                "success": True,
                "emails": [...],
                "nextPageToken": str or null,
                "total_count": int
            }
        """
        try:
            if not self.service:
                self._build_service()
            
            if not self.service:
                return {"error": "Gmail service not initialized. Please authenticate first."}
            
            # Ensure max_results doesn't exceed Gmail API limit
            max_results = min(max_results, 100)
            
            # Build request parameters
            request_params = {
                'userId': 'me',
                'maxResults': max_results,
                'q': query if query else 'in:inbox'
            }
            
            # Add page token if provided
            if page_token:
                request_params['pageToken'] = page_token
            
            print(f"DEBUG: Fetching emails with params: {request_params}")
            results = self.service.users().messages().list(**request_params).execute()
            
            messages = results.get('messages', [])
            next_page_token = results.get('nextPageToken')
            result_size_estimate = results.get('resultSizeEstimate', 0)
            
            print(f"DEBUG: Got {len(messages)} messages, nextPageToken: {next_page_token}")
            
            if not messages:
                return {
                    "success": True,
                    "emails": [],
                    "nextPageToken": next_page_token,
                    "total_count": 0,
                    "message": "No messages found"
                }
            
            emails = []
            for msg in messages:
                try:
                    msg_data = self.service.users().messages().get(
                        userId='me',
                        id=msg['id'],
                        format='full'
                    ).execute()
                    
                    headers = msg_data['payload']['headers']
                    email_data = {
                        'id': msg_data['id'],
                        'snippet': msg_data.get('snippet', ''),
                        'labels': msg_data.get('labelIds', []),
                    }
                    
                    # Extract email body
                    body = ""
                    if 'parts' in msg_data['payload']:
                        for part in msg_data['payload']['parts']:
                            if part['mimeType'] == 'text/plain':
                                if 'data' in part['body']:
                                    body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                                    break
                    else:
                        if 'body' in msg_data['payload'] and 'data' in msg_data['payload']['body']:
                            body = base64.urlsafe_b64decode(msg_data['payload']['body']['data']).decode('utf-8')
                    
                    email_data['body'] = body
                    
                    # Extract headers
                    for header in headers:
                        if header['name'] == 'Subject':
                            email_data['subject'] = header['value']
                        elif header['name'] == 'From':
                            email_data['from'] = header['value']
                        elif header['name'] == 'Date':
                            email_data['date'] = header['value']
                        elif header['name'] == 'To':
                            email_data['to'] = header['value']
                    
                    # Check if email is unread
                    email_data['unread'] = 'UNREAD' in email_data.get('labels', [])
                    
                    emails.append(email_data)
                except Exception as e:
                    print(f"Error processing email {msg.get('id')}: {e}")
                    continue
            
            print(f"DEBUG: Processed {len(emails)} emails successfully")
            return {
                "success": True,
                "emails": emails,
                "nextPageToken": next_page_token,
                "total_count": result_size_estimate,
                "count": len(emails)
            }
        except HttpError as error:
            print(f"ERROR: Gmail API error: {error}")
            return {"error": f"Gmail API error: {error}"}
        except Exception as e:
            print(f"ERROR: Failed to read inbox: {str(e)}")
            return {"error": f"Failed to read inbox: {str(e)}"}
    
    def search_emails(self, query: str, max_results: int = 10) -> Dict[str, Any]:
        """Search emails with query"""
        return self.read_inbox(max_results=max_results, query=query)
    
    def delete_email(self, email_id: str) -> Dict[str, Any]:
        """Delete an email by moving it to trash"""
        try:
            if not self.service:
                self._build_service()
            
            if not self.service:
                return {"error": "Gmail not connected. Please authenticate first."}
            
            # Move email to trash instead of permanently deleting
            self.service.users().messages().trash(
                userId='me',
                id=email_id
            ).execute()
            
            return {
                "success": True,
                "message": f"Email {email_id} moved to trash successfully"
            }
        except HttpError as error:
            return {"error": f"Gmail API error: {error}"}
        except Exception as e:
            return {"error": f"Failed to delete email: {str(e)}"}
    
    def check_connection(self) -> bool:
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