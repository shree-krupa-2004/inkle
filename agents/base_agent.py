from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseAgent(ABC):
    """Base class for all agents in the tourism system."""
    
    @abstractmethod
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process the input and return a response.
        
        Args:
            input_data: A dictionary containing the input data for processing.
            
        Returns:
            A dictionary containing the processed response.
        """
        pass
