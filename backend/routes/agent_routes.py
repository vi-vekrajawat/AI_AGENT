from fastapi import APIRouter, HTTPException
from typing import Optional

from models.schemas import UserCommand, AgentResponse
from agents.orchestrator import orchestrator
from agents.memory_manager import memory_manager
from models.database import db

router = APIRouter(prefix="/api/agent", tags=["agent"])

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
        # Check tools status
        tools_status = await orchestrator.check_tools_status(user_id)
        
        # Get user preferences
        user = await db.get_user(user_id)
        
        return {
            "tools": tools_status,
            "permission_mode": user.get('permission_mode', 'manual') if user else 'manual',
            "user_email": user.get('email') if user else None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/actions")
async def get_actions_history(user_id: str, limit: int = 50):
    """Get user's action history"""
    try:
        actions = await db.get_actions(user_id, limit=limit)
        return {"actions": actions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/memory")
async def get_memories(user_id: str, memory_type: Optional[str] = None, limit: int = 50):
    """Get user memories"""
    try:
        memories = await db.get_memories(user_id, memory_type=memory_type, limit=limit)
        return {"memories": memories}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary")
async def get_activity_summary(user_id: str, days: int = 7):
    """Get activity summary"""
    try:
        summary = await memory_manager.summarize_history(user_id, days=days)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))