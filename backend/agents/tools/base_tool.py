from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class BaseTool(ABC):
    """Base class for all AI agent tools"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.connected = False
    
    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute the tool with given parameters"""
        pass
    
    @abstractmethod
    async def check_connection(self) -> bool:
        """Check if tool is properly connected"""
        pass
    
    def get_schema(self) -> Dict[str, Any]:
        """Return OpenAI function calling schema for this tool"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.get_parameters()
        }
    
    @abstractmethod
    def get_parameters(self) -> Dict[str, Any]:
        """Return parameters schema for OpenAI function calling"""
        pass