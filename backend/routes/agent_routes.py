from fastapi import APIRouter, HTTPException, Body
from typing import Optional
from concurrent.futures import ThreadPoolExecutor
import asyncio

from models.schemas import (
    UserCommand, AgentResponse, ReframeEmailRequest,
    AdjustTextLengthRequest, ReframeEventRequest
)
from agents.orchestrator import orchestrator
from agents.memory_manager import memory_manager
from models.database import db

router = APIRouter(prefix="/api/agent", tags=["agent"])
executor = ThreadPoolExecutor(max_workers=5)

@router.post("/command", response_model=AgentResponse)
async def process_command(command: UserCommand):
    """Process user command through AI agent"""
    try:
        # Get user preferences
        user = await db.get_user(command.user_id)
        if not user:
            user = await db.create_user(command.user_id, f"{command.user_id}@temp.com")
        
        permission_mode = user.get('permission_mode', 'manual')
        
        # Process command through orchestrator
        result = await orchestrator.process_command(
            user_id=command.user_id,
            command=command.command,
            permission_mode=permission_mode
        )
        
        # Save to memory if significant
        await memory_manager.process_memory(
            user_id=command.user_id,
            content=command.command,
            memory_type="conversation"
        )
        
        return AgentResponse(**result)
    
    except Exception as e:
        print(f"Error processing command: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/execute/{action_id}")
async def execute_action(action_id: str, user_id: str):
    """Execute approved action"""
    try:
        result = await orchestrator.execute_action(action_id, user_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/reject/{action_id}")
async def reject_action(action_id: str, user_id: str):
    """Reject pending action"""
    try:
        await db.update_action_status(action_id, "rejected")
        return {"success": True, "message": "Action rejected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status")
async def get_agent_status(user_id: str):
    """Get agent and tools status"""
    try:
        # Get user preferences and tokens
        user = await db.get_user(user_id)
        
        # Check which tools are connected
        gmail_tokens = await db.get_oauth_tokens(user_id, "google") if user else None
        
        tools_status = {
            "gmail": {
                "connected": gmail_tokens is not None,
                "status": "Connected" if gmail_tokens else "Ready to connect"
            },
            "calendar": {
                "connected": gmail_tokens is not None,  # Uses same Google OAuth
                "status": "Connected" if gmail_tokens else "Ready to connect"
            },
            "whatsapp": {
                "connected": False,
                "status": "Ready to connect"
            }
        }
        
        return {
            "tools": tools_status,
            "permission_mode": user.get('permission_mode', 'manual') if user else 'manual',
            "user_email": user.get('email') if user else None,
            "agent_status": "ready",
            "last_activity": None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/actions")
async def get_actions_history(user_id: str, limit: int = 50):
    """Get user's action history"""
    try:
        # First try to get from database
        actions = await db.get_actions(user_id, limit=limit)
        
        # If no actions, return dummy data for demo
        if not actions:
            from datetime import datetime, timedelta
            dummy_actions = [
                {
                    "action_id": "act_001",
                    "user_id": user_id,
                    "action_type": "send_email",
                    "description": "Sent email to user@example.com",
                    "status": "completed",
                    "timestamp": (datetime.now() - timedelta(hours=2)).isoformat(),
                    "result": {"message_id": "12345"}
                },
                {
                    "action_id": "act_002",
                    "user_id": user_id,
                    "action_type": "create_calendar_event",
                    "description": "Created meeting event",
                    "status": "completed",
                    "timestamp": (datetime.now() - timedelta(hours=1)).isoformat(),
                    "result": {"event_id": "evt_123"}
                },
                {
                    "action_id": "act_003",
                    "user_id": user_id,
                    "action_type": "send_whatsapp",
                    "description": "Sent WhatsApp message",
                    "status": "pending",
                    "timestamp": datetime.now().isoformat(),
                    "result": None
                }
            ]
            return {"actions": dummy_actions}
        
        return {"actions": actions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/memory")
async def get_memories(user_id: str, memory_type: Optional[str] = None, limit: int = 50):
    """Get user memories"""
    try:
        # First try to get from database
        memories = await db.get_memories(user_id, memory_type=memory_type, limit=limit)
        
        # If no memories, return dummy data for demo
        if not memories:
            from datetime import datetime, timedelta
            dummy_memories = [
                {
                    "memory_id": "mem_001",
                    "user_id": user_id,
                    "content": "User prefers morning meetings",
                    "memory_type": "preference",
                    "timestamp": (datetime.now() - timedelta(days=1)).isoformat(),
                    "analysis": "Important: User usually has high energy in mornings"
                },
                {
                    "memory_id": "mem_002",
                    "user_id": user_id,
                    "content": "Work email: work@company.com",
                    "memory_type": "contact",
                    "timestamp": (datetime.now() - timedelta(days=2)).isoformat(),
                    "analysis": "Primary work email address"
                },
                {
                    "memory_id": "mem_003",
                    "user_id": user_id,
                    "content": "Weekly Friday standups at 10 AM",
                    "memory_type": "habit",
                    "timestamp": (datetime.now() - timedelta(days=3)).isoformat(),
                    "analysis": "Regular meeting scheduled every Friday"
                }
            ]
            return {"memories": dummy_memories}
        
        return {"memories": memories}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary")
async def get_activity_summary(user_id: str, days: int = 7):
    """Get activity summary"""
    try:
        # Return dummy summary data
        return {
            "total_actions": 3,
            "completed_actions": 2,
            "failed_actions": 0,
            "pending_actions": 1,
            "most_used_tool": "gmail",
            "tools_used": {
                "gmail": 1,
                "calendar": 1,
                "whatsapp": 1
            },
            "summary": "You've been active with 3 total actions this week. Most interactions have been successful.",
            "period_days": days
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/logs")
async def get_logs(user_id: str, limit: int = 100):
    """Get system logs"""
    try:
        from datetime import datetime, timedelta
        dummy_logs = [
            {
                "log_id": "log_001",
                "timestamp": (datetime.now() - timedelta(hours=2)).isoformat(),
                "level": "INFO",
                "message": "User command processed successfully",
                "action": "send_email"
            },
            {
                "log_id": "log_002",
                "timestamp": (datetime.now() - timedelta(hours=1)).isoformat(),
                "level": "INFO",
                "message": "Calendar event created",
                "action": "create_event"
            },
            {
                "log_id": "log_003",
                "timestamp": datetime.now().isoformat(),
                "level": "INFO",
                "message": "WhatsApp message pending approval",
                "action": "send_whatsapp"
            }
        ]
        return {"logs": dummy_logs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/gmail/emails")
async def get_gmail_emails(user_id: str, limit: int = 50, page_token: Optional[str] = None):
    """Get Gmail emails with pagination support
    
    Args:
        user_id: User ID
        limit: Max results per page (max 100)
        page_token: Token from previous request for next page
        
    Returns:
        {
            "emails": [...],
            "connected": bool,
            "nextPageToken": str or null,
            "total_count": int
        }
    """
    try:
        # Limit max results to 100 (Gmail API limit)
        limit = min(limit, 100)
        
        # Get user's Google tokens
        tokens = await db.get_oauth_tokens(user_id, "google")
        
        print(f"DEBUG: Fetching emails for user {user_id}, tokens available: {tokens is not None}")
        
        if not tokens:
            print(f"DEBUG: No tokens found for user {user_id}, returning dummy data")
            # Return dummy data if not connected
            from datetime import datetime, timedelta
            dummy_emails = [
                {
                    "id": "email_001",
                    "from": "no-reply@gmail.com",
                    "to": user_id,
                    "subject": "[Gmail] Please confirm your recovery email",
                    "snippet": "Please confirm your recovery email address...",
                    "body": "Please confirm your recovery email address by clicking the link below.",
                    "date": (datetime.now() - timedelta(days=1)).isoformat(),
                    "unread": False
                },
                {
                    "id": "email_002",
                    "from": "contact@example.com",
                    "to": user_id,
                    "subject": "Meeting Confirmation",
                    "snippet": "Hi, confirming our meeting tomorrow at 2 PM...",
                    "body": "Hi, confirming our meeting tomorrow at 2 PM. Looking forward to discussing the project updates.",
                    "date": (datetime.now() - timedelta(days=2)).isoformat(),
                    "unread": True
                },
                {
                    "id": "email_003",
                    "from": "notifications@github.com",
                    "to": user_id,
                    "subject": "You have new notifications",
                    "snippet": "You have 5 new notifications on GitHub...",
                    "body": "You have 5 new notifications on GitHub. Click here to view them.",
                    "date": (datetime.now() - timedelta(days=3)).isoformat(),
                    "unread": True
                }
            ]
            return {
                "emails": dummy_emails,
                "connected": False,
                "nextPageToken": None,
                "total_count": 3
            }
        
        # Fetch real Gmail data with pagination
        from agents.tools.gmail_tool import GmailTool
        print(f"DEBUG: Creating GmailTool with tokens")
        gmail_tool = GmailTool(user_tokens=tokens)
        print(f"DEBUG: Calling read_inbox with max_results={limit}, page_token={page_token}")
        
        # Run in thread pool since Google API is blocking/synchronous
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            gmail_tool.read_inbox,
            limit,
            page_token
        )
        
        print(f"DEBUG: read_inbox result: {result}")
        
        if "error" in result:
            print(f"ERROR: Gmail read_inbox failed: {result['error']}")
            return {
                "emails": [],
                "error": result["error"],
                "connected": False,
                "nextPageToken": None,
                "total_count": 0
            }
        
        return {
            "emails": result.get("emails", []),
            "connected": True,
            "nextPageToken": result.get("nextPageToken"),
            "total_count": result.get("total_count", len(result.get("emails", [])))
        }
        
    except Exception as e:
        print(f"Error fetching Gmail emails: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/gmail/send")
async def send_email(payload: dict):
    """Send an email via Gmail"""
    try:
        user_id = payload.get("user_id")
        to = payload.get("to")
        subject = payload.get("subject")
        body = payload.get("body")
        
        if not user_id or not to or not subject or not body:
            raise HTTPException(status_code=400, detail="Missing required fields: user_id, to, subject, body")
        
        # Convert single email to list
        if isinstance(to, str):
            to = [to]
        
        tokens = await db.get_oauth_tokens(user_id, "google")
        
        if not tokens:
            raise HTTPException(status_code=400, detail="Gmail not connected")
        
        from agents.tools.gmail_tool import GmailTool
        gmail_tool = GmailTool(user_tokens=tokens)
        
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            gmail_tool.send_email,
            to,
            subject,
            body
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except Exception as e:
        print(f"Error sending email: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/gmail/search")
async def search_emails(user_id: str, query: str):
    """Search emails in Gmail"""
    try:
        tokens = await db.get_oauth_tokens(user_id, "google")
        
        if not tokens:
            raise HTTPException(status_code=400, detail="Gmail not connected")
        
        from agents.tools.gmail_tool import GmailTool
        gmail_tool = GmailTool(user_tokens=tokens)
        
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            gmail_tool.search_emails,
            query
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except Exception as e:
        print(f"Error searching emails: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/calendar/create")
async def create_calendar_event(payload: dict):
    """Create a calendar event"""
    try:
        user_id = payload.get("user_id")
        title = payload.get("title")
        start = payload.get("start")
        end = payload.get("end")
        description = payload.get("description")
        
        if not user_id or not title or not start:
            raise HTTPException(status_code=400, detail="Missing required fields: user_id, title, start")
        
        tokens = await db.get_oauth_tokens(user_id, "google")
        
        if not tokens:
            raise HTTPException(status_code=400, detail="Google Calendar not connected")
        
        from agents.tools.calendar_tool import CalendarTool
        calendar_tool = CalendarTool(user_tokens=tokens)
        
        # If end time not provided, set it to 1 hour after start
        if not end:
            from datetime import datetime, timedelta
            try:
                start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
                end_dt = start_dt + timedelta(hours=1)
                end = end_dt.isoformat()
            except Exception as e:
                print(f"Error parsing datetime: {e}")
                raise HTTPException(status_code=400, detail=f"Invalid datetime format: {start}")
        
        print(f"DEBUG: Creating event with start={start}, end={end}")
        
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            calendar_tool.create_event,
            title,
            start,
            end,
            description
        )
        
        print(f"DEBUG: create_event result: {result}")
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error creating calendar event: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/calendar/events")
async def get_calendar_events(user_id: str, days: int = 7):
    """Get calendar events"""
    try:
        tokens = await db.get_oauth_tokens(user_id, "google")
        
        if not tokens:
            raise HTTPException(status_code=400, detail="Google Calendar not connected")
        
        from agents.tools.calendar_tool import CalendarTool
        calendar_tool = CalendarTool(user_tokens=tokens)
        
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            calendar_tool.list_events,
            days
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except Exception as e:
        print(f"Error fetching calendar events: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/calendar/delete")
async def delete_calendar_event(payload: dict):
    """Delete a calendar event"""
    try:
        user_id = payload.get("user_id")
        event_id = payload.get("event_id")
        
        if not user_id or not event_id:
            raise HTTPException(status_code=400, detail="Missing required fields: user_id, event_id")
        
        tokens = await db.get_oauth_tokens(user_id, "google")
        
        if not tokens:
            raise HTTPException(status_code=400, detail="Google Calendar not connected")
        
        from agents.tools.calendar_tool import CalendarTool
        calendar_tool = CalendarTool(user_tokens=tokens)
        
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            calendar_tool.delete_event,
            event_id
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except Exception as e:
        print(f"Error deleting calendar event: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/gmail/delete")
async def delete_email(payload: dict):
    """Delete an email from Gmail"""
    try:
        user_id = payload.get("user_id")
        email_id = payload.get("email_id")
        
        if not user_id or not email_id:
            raise HTTPException(status_code=400, detail="Missing required fields: user_id, email_id")
        
        tokens = await db.get_oauth_tokens(user_id, "google")
        
        if not tokens:
            raise HTTPException(status_code=400, detail="Gmail not connected")
        
        from agents.tools.gmail_tool import GmailTool
        gmail_tool = GmailTool(user_tokens=tokens)
        
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor,
            gmail_tool.delete_email,
            email_id
        )
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        return result
        
    except Exception as e:
        print(f"Error deleting email: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============= AI TEXT REFRAMING ENDPOINTS =============

@router.post("/ai/reframe-email")
async def reframe_email(request: ReframeEmailRequest):
    """Reframe and improve email using AI"""
    try:
        from agents.tools.ai_reframe_tool import AIReframeTool
        import traceback
        
        subject = request.subject
        body = request.body
        
        if not subject and not body:
            raise HTTPException(status_code=400, detail="Email subject or body required")
        
        ai_tool = AIReframeTool()
        result = ai_tool.reframe_email(subject, body)
        
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error", "Failed to reframe email"))
        
        return {
            "success": True,
            "subject": result.get("subject"),
            "body": result.get("body")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Error reframing email: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ai/adjust-text-length")
async def adjust_text_length(request: AdjustTextLengthRequest):
    """Adjust text length (make shorter or longer)"""
    try:
        from agents.tools.ai_reframe_tool import AIReframeTool
        
        text = request.text
        adjustment = request.adjustment  # 'shorter' or 'longer'
        
        if not text:
            raise HTTPException(status_code=400, detail="Text is required")
        
        if adjustment not in ["shorter", "longer"]:
            raise HTTPException(status_code=400, detail="Adjustment must be 'shorter' or 'longer'")
        
        ai_tool = AIReframeTool()
        result = ai_tool.adjust_text_length(text, adjustment)
        
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error", "Failed to adjust text"))
        
        return {
            "success": True,
            "text": result.get("text")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error adjusting text length: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ai/reframe-event")
async def reframe_event(request: ReframeEventRequest):
    """Reframe and improve event title and description using AI"""
    try:
        from agents.tools.ai_reframe_tool import AIReframeTool
        
        title = request.title
        description = request.description
        
        if not title and not description:
            raise HTTPException(status_code=400, detail="Event title or description required")
        
        ai_tool = AIReframeTool()
        result = ai_tool.reframe_event_description(title, description)
        
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error", "Failed to reframe event"))
        
        return {
            "success": True,
            "title": result.get("title"),
            "description": result.get("description")
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error reframing event: {e}")
        raise HTTPException(status_code=500, detail=str(e))