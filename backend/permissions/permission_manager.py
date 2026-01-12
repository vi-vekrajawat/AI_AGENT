from models.schemas import PermissionMode
from typing import List

class PermissionManager:
    """Manages permission modes and action validation"""
    
    # Dangerous actions that always require approval
    DANGEROUS_ACTIONS = [
        "delete",
        "remove",
        "transfer",
        "payment",
        "purchase"
    ]
    
    # Actions allowed in autonomous mode
    SAFE_AUTONOMOUS_ACTIONS = [
        "read",
        "list",
        "search",
        "check"
    ]
    
    @staticmethod
    def requires_approval(permission_mode: str, action: str, tool: str) -> bool:
        """Determine if an action requires user approval"""
        
        # Manual mode: everything requires approval
        if permission_mode == PermissionMode.MANUAL:
            return True
        
        # Check if action is dangerous
        if any(danger in action.lower() for danger in PermissionManager.DANGEROUS_ACTIONS):
            return True
        
        # Assisted mode: most actions require approval
        if permission_mode == PermissionMode.ASSISTED:
            # Only safe read operations don't require approval
            if any(safe in action.lower() for safe in PermissionManager.SAFE_AUTONOMOUS_ACTIONS):
                return False
            return True
        
        # Autonomous mode: only dangerous actions require approval
        if permission_mode == PermissionMode.AUTONOMOUS:
            return False
        
        # Default to safe: require approval
        return True
    
    @staticmethod
    def validate_action(tool: str, function: str, parameters: dict) -> tuple[bool, str]:
        """Validate action parameters and safety"""
        
        # Check for email actions
        if tool == "gmail" and function == "send_email":
            if not parameters.get("to"):
                return False, "Email recipient is required"
            if not parameters.get("subject"):
                return False, "Email subject is required"
            if not parameters.get("body"):
                return False, "Email body is required"
        
        # Check for calendar actions
        elif tool == "calendar" and function == "create_event":
            if not parameters.get("title"):
                return False, "Event title is required"
            if not parameters.get("start_time") or not parameters.get("end_time"):
                return False, "Event start and end times are required"
        
        # Check for WhatsApp actions
        elif tool == "whatsapp" and function == "send_message":
            if not parameters.get("phone_number"):
                return False, "Phone number is required"
            if not parameters.get("message"):
                return False, "Message content is required"
        
        return True, "Action is valid"
    
    @staticmethod
    def get_approval_message(tool: str, function: str, parameters: dict) -> str:
        """Generate human-readable approval message"""
        
        if tool == "gmail" and function == "send_email":
            return f"Send email to {', '.join(parameters.get('to', []))} with subject '{parameters.get('subject')}'"
        
        elif tool == "calendar" and function == "create_event":
            return f"Create calendar event '{parameters.get('title')}' from {parameters.get('start_time')} to {parameters.get('end_time')}"
        
        elif tool == "whatsapp" and function == "send_message":
            return f"Send WhatsApp message to {parameters.get('phone_number')}: '{parameters.get('message')[:50]}...'"
        
        else:
            return f"Execute {tool}.{function}"

permission_manager = PermissionManager()