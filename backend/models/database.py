from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime
import os
from typing import Optional, List, Dict, Any

class Database:
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.db = None

    async def connect(self, mongo_url: str, db_name: str):
        self.client = AsyncIOMotorClient(mongo_url)
        self.db = self.client[db_name]
        print(f"Connected to MongoDB: {db_name}")

    async def close(self):
        if self.client:
            self.client.close()
            print("MongoDB connection closed")

    # User Management
    async def create_user(self, user_id: str, email: str) -> Dict[str, Any]:
        user = {
            "user_id": user_id,
            "email": email,
            "created_at": datetime.now(),
            "permission_mode": "manual",
            "tools_connected": []
        }
        await self.db.users.insert_one(user)
        return user

    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        return await self.db.users.find_one({"user_id": user_id}, {"_id": 0})

    # Action Logs
    async def save_action(self, action_data: Dict[str, Any]) -> str:
        action_data["timestamp"] = datetime.now()
        result = await self.db.actions.insert_one(action_data)
        return str(result.inserted_id)

    async def get_actions(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        cursor = self.db.actions.find(
            {"user_id": user_id},
            {"_id": 0}
        ).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)

    async def update_action_status(self, action_id: str, status: str, result: Optional[Dict] = None, error: Optional[str] = None):
        update_data = {
            "status": status,
            "updated_at": datetime.now()
        }
        if result:
            update_data["result"] = result
        if error:
            update_data["error"] = error
        await self.db.actions.update_one(
            {"action_id": action_id},
            {"$set": update_data}
        )

    # Memory Management
    async def save_memory(self, memory_data: Dict[str, Any]):
        memory_data["timestamp"] = datetime.now()
        await self.db.memories.insert_one(memory_data)

    async def get_memories(self, user_id: str, memory_type: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        query = {"user_id": user_id}
        if memory_type:
            query["memory_type"] = memory_type
        
        cursor = self.db.memories.find(
            query,
            {"_id": 0}
        ).sort("timestamp", -1).limit(limit)
        return await cursor.to_list(length=limit)

    # Conversation History
    async def save_conversation(self, user_id: str, role: str, content: str):
        conversation = {
            "user_id": user_id,
            "role": role,
            "content": content,
            "timestamp": datetime.now()
        }
        await self.db.conversations.insert_one(conversation)

    async def get_conversation_history(self, user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        cursor = self.db.conversations.find(
            {"user_id": user_id},
            {"_id": 0}
        ).sort("timestamp", -1).limit(limit)
        messages = await cursor.to_list(length=limit)
        return list(reversed(messages))

    # Tool Status
    async def save_tool_status(self, user_id: str, tool: str, status_data: Dict[str, Any]):
        status_data.update({
            "user_id": user_id,
            "tool": tool,
            "last_check": datetime.now()
        })
        await self.db.tool_status.update_one(
            {"user_id": user_id, "tool": tool},
            {"$set": status_data},
            upsert=True
        )

    async def get_tool_status(self, user_id: str) -> List[Dict[str, Any]]:
        cursor = self.db.tool_status.find(
            {"user_id": user_id},
            {"_id": 0}
        )
        return await cursor.to_list(length=10)

    # OAuth Tokens
    async def save_oauth_tokens(self, user_id: str, provider: str, tokens: Dict[str, Any]):
        await self.db.oauth_tokens.update_one(
            {"user_id": user_id, "provider": provider},
            {"$set": {
                "tokens": tokens,
                "updated_at": datetime.now()
            }},
            upsert=True
        )

    async def get_oauth_tokens(self, user_id: str, provider: str) -> Optional[Dict[str, Any]]:
        doc = await self.db.oauth_tokens.find_one(
            {"user_id": user_id, "provider": provider},
            {"_id": 0}
        )
        return doc["tokens"] if doc else None

db = Database()