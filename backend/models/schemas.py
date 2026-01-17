from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class PermissionMode(str, Enum):
    MANUAL = "manual"
    ASSISTED = "assisted"
    AUTONOMOUS = "autonomous"

class ToolType(str, Enum):
    GMAIL = "gmail"
    CALENDAR = "calendar"
    WHATSAPP = "whatsapp"

class ActionStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"

class UserCommand(BaseModel):
    command: str
    user_id: str
    timestamp: datetime = Field(default_factory=datetime.now)

class ToolCall(BaseModel):
    tool: ToolType
    function: str
    parameters: Dict[str, Any]
    requires_approval: bool = True

class AgentResponse(BaseModel):
    message: str
    tool_calls: List[ToolCall] = []
    requires_approval: bool = False
    action_id: Optional[str] = None

class ActionLog(BaseModel):
    action_id: str
    user_id: str
    tool: ToolType
    function: str
    parameters: Dict[str, Any]
    status: ActionStatus
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timestamp: datetime
    approved_at: Optional[datetime] = None

class Memory(BaseModel):
    user_id: str
    content: str
    memory_type: str  # "conversation", "preference", "contact", "habit"
    timestamp: datetime
    metadata: Dict[str, Any] = {}

class ToolStatus(BaseModel):
    tool: ToolType
    connected: bool
    last_check: datetime
    user_email: Optional[str] = None
    error: Optional[str] = None

class SendEmailRequest(BaseModel):
    to: List[str]
    subject: str
    body: str
    cc: Optional[List[str]] = None
    bcc: Optional[List[str]] = None

class CreateEventRequest(BaseModel):
    title: str
    start_time: str  # ISO format
    end_time: str    # ISO format
    description: Optional[str] = None
    attendees: Optional[List[str]] = None

class SendWhatsAppRequest(BaseModel):
    phone_number: str
    message: str

class UserPreferences(BaseModel):
    user_id: str
    permission_mode: PermissionMode = PermissionMode.MANUAL
    auto_approve_tools: List[ToolType] = []
    notification_preferences: Dict[str, bool] = {}

class ReframeEmailRequest(BaseModel):
    subject: str
    body: str

class AdjustTextLengthRequest(BaseModel):
    text: str
    adjustment: str  # 'shorter' or 'longer'

class ReframeEventRequest(BaseModel):
    title: str
    description: str