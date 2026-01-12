from agents.tools.base_tool import BaseTool
from typing import Dict, Any, Optional, List
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime
import os

class CalendarTool(BaseTool):
    def __init__(self, user_tokens: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="calendar",
            description="Create and manage Google Calendar events. Can create events, list upcoming events, and check availability."
        )
        self.user_tokens = user_tokens
        self.service = None
        if user_tokens:
            self._build_service()
    
    def _build_service(self):
        """Build Calendar service with user tokens"""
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
                self.user_tokens['access_token'] = creds.token
            
            self.service = build('calendar', 'v3', credentials=creds)
            self.connected = True
            return self.service
        except Exception as e:
            print(f"Error building Calendar service: {e}")
            self.connected = False
            return None
    
    async def execute(self, function: str, **kwargs) -> Dict[str, Any]:
        """Execute Calendar functions"""
        if function == "create_event":
            return await self.create_event(**kwargs)
        elif function == "list_events":
            return await self.list_events(**kwargs)
        elif function == "delete_event":
            return await self.delete_event(**kwargs)
        else:
            return {"error": f"Unknown function: {function}"}
    
    async def create_event(self, title: str, start_time: str, end_time: str, description: Optional[str] = None, attendees: Optional[List[str]] = None) -> Dict[str, Any]:
        """Create a calendar event"""
        try:
            if not self.service:
                self._build_service()
            
            if not self.service:
                return {"error": "Calendar not connected. Please authenticate first."}
            
            event = {
                'summary': title,
                'description': description or '',
                'start': {
                    'dateTime': start_time,
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': end_time,
                    'timeZone': 'UTC',
                },
            }
            
            if attendees:
                event['attendees'] = [{'email': email} for email in attendees]
            
            created_event = self.service.events().insert(
                calendarId='primary',
                body=event
            ).execute()
            
            return {
                "success": True,
                "event_id": created_event['id'],
                "event_link": created_event.get('htmlLink'),
                "message": f"Event '{title}' created successfully"
            }
        except HttpError as error:
            return {"error": f"Calendar API error: {error}"}
        except Exception as e:
            return {"error": f"Failed to create event: {str(e)}"}
    
    async def list_events(self, max_results: int = 10, time_min: Optional[str] = None) -> Dict[str, Any]:
        """List upcoming calendar events"""
        try:
            if not self.service:
                self._build_service()
            
            if not self.service:
                return {"error": "Calendar not connected. Please authenticate first."}
            
            if not time_min:
                time_min = datetime.utcnow().isoformat() + 'Z'
            
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=time_min,
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            if not events:
                return {"success": True, "events": [], "message": "No upcoming events found"}
            
            formatted_events = []
            for event in events:
                start = event['start'].get('dateTime', event['start'].get('date'))
                formatted_events.append({
                    'id': event['id'],
                    'title': event.get('summary', 'No title'),
                    'start': start,
                    'description': event.get('description', ''),
                    'link': event.get('htmlLink')
                })
            
            return {
                "success": True,
                "events": formatted_events,
                "count": len(formatted_events)
            }
        except HttpError as error:
            return {"error": f"Calendar API error: {error}"}
        except Exception as e:
            return {"error": f"Failed to list events: {str(e)}"}
    
    async def delete_event(self, event_id: str) -> Dict[str, Any]:
        """Delete a calendar event"""
        try:
            if not self.service:
                self._build_service()
            
            if not self.service:
                return {"error": "Calendar not connected. Please authenticate first."}
            
            self.service.events().delete(
                calendarId='primary',
                eventId=event_id
            ).execute()
            
            return {
                "success": True,
                "message": "Event deleted successfully"
            }
        except HttpError as error:
            return {"error": f"Calendar API error: {error}"}
        except Exception as e:
            return {"error": f"Failed to delete event: {str(e)}"}
    
    async def check_connection(self) -> bool:
        """Check if Calendar is connected"""
        try:
            if not self.service:
                self._build_service()
            
            if self.service:
                # Try to list calendars to verify connection
                self.service.calendarList().list().execute()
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
                    "enum": ["create_event", "list_events", "delete_event"],
                    "description": "The Calendar function to execute"
                },
                "title": {
                    "type": "string",
                    "description": "Event title (for create_event)"
                },
                "start_time": {
                    "type": "string",
                    "description": "Event start time in ISO 8601 format (for create_event)"
                },
                "end_time": {
                    "type": "string",
                    "description": "Event end time in ISO 8601 format (for create_event)"
                },
                "description": {
                    "type": "string",
                    "description": "Event description (for create_event)"
                },
                "attendees": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of attendee emails (for create_event)"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of events to retrieve (for list_events)"
                },
                "event_id": {
                    "type": "string",
                    "description": "Event ID to delete (for delete_event)"
                }
            },
            "required": ["function"]
        }