from emergentintegrations.llm.chat import LlmChat, UserMessage
from typing import Dict, Any, List, Optional
import json
import os
from datetime import datetime
import uuid

from agents.tools.gmail_tool import GmailTool
from agents.tools.calendar_tool import CalendarTool
from agents.tools.whatsapp_tool import WhatsAppTool
from models.database import db
from models.schemas import ActionStatus

class AIOrchestrator:
    """Main AI agent brain that orchestrates tool calls and actions"""
    
    def __init__(self):
        self.api_key = os.environ.get('EMERGENT_LLM_KEY')
        self.tools = {}
        
    def initialize_tools(self, user_id: str, gmail_tokens: Optional[Dict] = None, calendar_tokens: Optional[Dict] = None):
        """Initialize tools with user credentials"""
        self.tools = {
            "gmail": GmailTool(gmail_tokens) if gmail_tokens else GmailTool(),
            "calendar": CalendarTool(calendar_tokens) if calendar_tokens else CalendarTool(),
            "whatsapp": WhatsAppTool()
        }
    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get OpenAI function calling schemas for all available tools"""
        return [tool.get_schema() for tool in self.tools.values()]
    
    async def process_command(self, user_id: str, command: str, permission_mode: str = "manual") -> Dict[str, Any]:
        """Process natural language command and decide on actions"""
        try:
            # Get user's conversation history
            history = await db.get_conversation_history(user_id, limit=10)
            
            # Get user context from memory
            recent_memories = await db.get_memories(user_id, limit=5)
            context = self._build_context(recent_memories)
            
            # Get OAuth tokens
            gmail_tokens = await db.get_oauth_tokens(user_id, "google")
            
            # Initialize tools
            self.initialize_tools(user_id, gmail_tokens, gmail_tokens)
            
            # Create LLM chat session
            system_message = f"""
            You are a personal AI assistant with access to real-world tools.
            Your job is to understand the user's intent and decide which tool to call.
            
            Available tools: Gmail (send/read emails), Google Calendar (create/list events), WhatsApp (send messages)
            
            User context: {context}
            
            IMPORTANT RULES:
            1. Always use function calling to execute actions
            2. Never hallucinate actions - only use the tools provided
            3. Be precise with parameters
            4. For email addresses and phone numbers, ask for clarification if not provided
            5. For calendar events, always ask for start and end times in ISO 8601 format
            
            Permission mode: {permission_mode}
            - manual: User must approve every action
            - assisted: Suggest action and wait for approval
            - autonomous: Execute immediately (use with caution)
            """
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"agent_{user_id}",
                system_message=system_message
            ).with_model("openai", "gpt-4o")
            
            # Build messages
            messages = []
            for msg in history:
                messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            # Add current command
            user_message = UserMessage(text=command)
            
            # Save conversation
            await db.save_conversation(user_id, "user", command)
            
            # Get LLM response with function calling
            response = await chat.send_message(user_message)
            
            # Save assistant response
            await db.save_conversation(user_id, "assistant", response)
            
            # Parse response for tool calls
            tool_calls = self._parse_tool_calls(response)
            
            if tool_calls:
                # Generate action ID
                action_id = str(uuid.uuid4())
                
                # Save pending action
                for tool_call in tool_calls:
                    await db.save_action({
                        "action_id": action_id,
                        "user_id": user_id,
                        "tool": tool_call["tool"],
                        "function": tool_call["function"],
                        "parameters": tool_call["parameters"],
                        "status": ActionStatus.PENDING if permission_mode == "manual" else ActionStatus.APPROVED
                    })
                
                return {
                    "message": response,
                    "tool_calls": tool_calls,
                    "requires_approval": permission_mode == "manual",
                    "action_id": action_id
                }
            else:
                return {
                    "message": response,
                    "tool_calls": [],
                    "requires_approval": False
                }
        
        except Exception as e:
            print(f"Error processing command: {e}")
            return {
                "error": f"Failed to process command: {str(e)}",
                "message": "I encountered an error processing your request. Please try again."
            }
    
    async def execute_action(self, action_id: str, user_id: str) -> Dict[str, Any]:
        """Execute approved action"""
        try:
            # Get action details
            actions = await db.get_actions(user_id, limit=100)
            action = next((a for a in actions if a.get("action_id") == action_id), None)
            
            if not action:
                return {"error": "Action not found"}
            
            if action["status"] not in [ActionStatus.PENDING, ActionStatus.APPROVED]:
                return {"error": f"Action already {action['status']}"}
            
            # Update status to executing
            await db.update_action_status(action_id, ActionStatus.EXECUTING)
            
            # Get tool
            tool_name = action["tool"]
            if tool_name not in self.tools:
                return {"error": f"Tool {tool_name} not available"}
            
            tool = self.tools[tool_name]
            
            # Execute tool
            result = await tool.execute(
                function=action["function"],
                **action["parameters"]
            )
            
            if "error" in result:
                await db.update_action_status(action_id, ActionStatus.FAILED, error=result["error"])
                return result
            else:
                await db.update_action_status(action_id, ActionStatus.COMPLETED, result=result)
                
                # Save to memory
                await db.save_memory({
                    "user_id": user_id,
                    "content": f"Executed {tool_name}.{action['function']} with result: {result.get('message', 'Success')}",
                    "memory_type": "action",
                    "metadata": {
                        "tool": tool_name,
                        "function": action["function"],
                        "action_id": action_id
                    }
                })
                
                return result
        
        except Exception as e:
            await db.update_action_status(action_id, ActionStatus.FAILED, error=str(e))
            return {"error": f"Failed to execute action: {str(e)}"}
    
    async def check_tools_status(self, user_id: str) -> Dict[str, Any]:
        """Check connection status of all tools"""
        status = {}
        for name, tool in self.tools.items():
            is_connected = await tool.check_connection()
            status[name] = {
                "connected": is_connected,
                "name": tool.name,
                "description": tool.description
            }
            
            # Save to database
            await db.save_tool_status(user_id, name, {
                "connected": is_connected,
                "error": None if is_connected else "Not connected"
            })
        
        return status
    
    def _build_context(self, memories: List[Dict[str, Any]]) -> str:
        """Build context from memories"""
        if not memories:
            return "No previous context available."
        
        context_parts = []
        for memory in memories:
            context_parts.append(f"- {memory.get('content', '')}")
        
        return "\n".join(context_parts)
    
    def _parse_tool_calls(self, response: str) -> List[Dict[str, Any]]:
        """Parse tool calls from LLM response"""
        # This is a simplified parser
        # In production, use the actual function calling response from OpenAI
        tool_calls = []
        
        # Check if response contains function call indicators
        if "gmail" in response.lower() and "send" in response.lower():
            # Extract parameters from response (simplified)
            # In production, use structured function calling
            pass
        
        return tool_calls

orchestrator = AIOrchestrator()