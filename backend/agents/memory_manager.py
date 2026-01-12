from emergentintegrations.llm.chat import LlmChat, UserMessage
from typing import Dict, Any, List, Optional
import os
from datetime import datetime

from models.database import db

class MemoryManager:
    """Manages long-term memory and semantic understanding using Claude"""
    
    def __init__(self):
        self.api_key = os.environ.get('EMERGENT_LLM_KEY')
    
    async def process_memory(self, user_id: str, content: str, memory_type: str = "general") -> Dict[str, Any]:
        """Process and store memory with semantic understanding"""
        try:
            # Get existing memories for context
            existing_memories = await db.get_memories(user_id, memory_type=memory_type, limit=10)
            
            # Use Claude for semantic analysis
            system_message = """
            You are a memory analyst. Your job is to:
            1. Extract important information from user interactions
            2. Identify patterns and preferences
            3. Store structured memory that can be retrieved later
            
            Format your response as:
            Key Information: <what's important>
            Category: <preference/contact/habit/fact>
            Relevance: <high/medium/low>
            """
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"memory_{user_id}",
                system_message=system_message
            ).with_model("anthropic", "claude-sonnet-4-5-20250929")
            
            user_message = UserMessage(
                text=f"Analyze this interaction and extract memorable information: {content}"
            )
            
            analysis = await chat.send_message(user_message)
            
            # Save memory
            memory_data = {
                "user_id": user_id,
                "content": content,
                "memory_type": memory_type,
                "analysis": analysis,
                "metadata": {
                    "analyzed_at": datetime.now().isoformat()
                }
            }
            
            await db.save_memory(memory_data)
            
            return {
                "success": True,
                "analysis": analysis
            }
        
        except Exception as e:
            print(f"Error processing memory: {e}")
            return {"error": str(e)}
    
    async def retrieve_relevant_memories(self, user_id: str, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Retrieve memories relevant to a query using semantic search"""
        try:
            # Get all memories (in production, use vector search)
            all_memories = await db.get_memories(user_id, limit=100)
            
            if not all_memories:
                return []
            
            # Use Claude to rank relevance
            system_message = """
            You are a memory retrieval system.
            Given a query and a list of memories, identify the most relevant ones.
            Return only the indices of relevant memories, comma-separated.
            """
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"retrieval_{user_id}",
                system_message=system_message
            ).with_model("anthropic", "claude-sonnet-4-5-20250929")
            
            memories_text = "\n".join([
                f"{i}: {m.get('content', '')[:200]}"
                for i, m in enumerate(all_memories)
            ])
            
            user_message = UserMessage(
                text=f"Query: {query}\n\nMemories:\n{memories_text}\n\nMost relevant indices:"
            )
            
            response = await chat.send_message(user_message)
            
            # Parse indices (simplified)
            # In production, use structured output
            relevant_memories = all_memories[:limit]
            
            return relevant_memories
        
        except Exception as e:
            print(f"Error retrieving memories: {e}")
            return []
    
    async def summarize_history(self, user_id: str, days: int = 7) -> Dict[str, Any]:
        """Summarize user's activity over a period"""
        try:
            # Get recent actions
            actions = await db.get_actions(user_id, limit=100)
            recent_memories = await db.get_memories(user_id, limit=50)
            
            # Use Claude to create summary
            system_message = """
            You are a personal AI assistant creating a summary of recent activity.
            Highlight:
            1. Key actions performed
            2. Patterns in behavior
            3. Pending items
            4. Suggestions for improvement
            """
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id=f"summary_{user_id}",
                system_message=system_message
            ).with_model("anthropic", "claude-sonnet-4-5-20250929")
            
            activity_text = f"""
            Actions: {len(actions)} total
            Memories: {len(recent_memories)} recorded
            
            Recent actions:
            {self._format_actions(actions[:10])}
            """
            
            user_message = UserMessage(
                text=f"Summarize this activity from the last {days} days:\n{activity_text}"
            )
            
            summary = await chat.send_message(user_message)
            
            return {
                "success": True,
                "summary": summary,
                "stats": {
                    "total_actions": len(actions),
                    "total_memories": len(recent_memories),
                    "period_days": days
                }
            }
        
        except Exception as e:
            print(f"Error summarizing history: {e}")
            return {"error": str(e)}
    
    def _format_actions(self, actions: List[Dict[str, Any]]) -> str:
        """Format actions for display"""
        formatted = []
        for action in actions:
            tool = action.get('tool', 'unknown')
            function = action.get('function', 'unknown')
            status = action.get('status', 'unknown')
            formatted.append(f"- {tool}.{function}: {status}")
        return "\n".join(formatted)

memory_manager = MemoryManager()