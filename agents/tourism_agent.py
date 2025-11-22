# agents/tourism_agent.py
from typing import Dict, Any
from .base_agent import BaseAgent
from .weather_agent import WeatherAgent
from .places_agent import PlacesAgent
import re

class TourismAgent(BaseAgent):
    """Main tourism agent that orchestrates the system."""
    
    def __init__(self):
        self.weather_agent = WeatherAgent()
        self.places_agent = PlacesAgent()
    
    def extract_location(self, message: str) -> str:
        """Extract location from user message."""
        # Simple pattern matching to extract location
        patterns = [
            # "what places in bangalore", "where to visit in bangalore"
            r'(?:places|visit|go|attractions|things to (?:do|see)).*?(?:in|at)\s+([A-Za-z0-9\s,]+?)(?:\s+and\s|\?|$)',
            # "I'm going to bangalore"
            r'(?:go to|visit|travel to|in|at|from)\s+([A-Za-z0-9\s,]+?)(?:\s+and\s|\s+\w+\s*\??\s*$|\s*\?|\s*$|,)',
            # "I want to go to bangalore"
            r'(?:I\'m going to|I am going to|I will go to|I want to go to|I want to visit|I want to travel to)\s+([A-Za-z0-9\s,]+?)(?:\s+and\s|\s+\w+\s*\??\s*$|\s*\?|\s*$|,)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                location = match.group(1).strip()
                # Clean up the location string
                location = re.sub(r'[^\w\s,]', '', location).strip()
                return location
        return ""
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process the user's query and return a response."""
        message = input_data.get("message", "")
        location = self.extract_location(message)
        
        if not location:
            return {"response": "I couldn't determine the location from your message. Please specify where you want to go."}
        
        message_lower = message.lower()
        needs_weather = any(word in message_lower for word in ["temperature", "weather", "rain", "sunny", "forecast"])
        needs_places = any(word in message_lower for word in ["places", "visit", "see", "attractions", "things to do", "plan", "trip"])
        
        # If neither is specified, provide both
        if not needs_weather and not needs_places:
            needs_weather = True
            needs_places = True
        
        response_parts = []
        location_display = location  # Use original location name from user input
        
        # Store weather data for UI
        full_weather_data = None
        
        # Get weather information if needed
        weather_data = None
        if needs_weather:
            weather_data = await self.weather_agent.process({"location": location})
            if weather_data.get("error"):
                # Check if it's a location not found error
                if "not found" in weather_data.get("error", "").lower() or "could not find" in weather_data.get("error", "").lower():
                    return {"response": "It doesn't know this place exist"}
                return {"response": f"Sorry, I couldn't get weather information for {location}."}
            # Keep original location name, don't use geocoded name
            weather_desc = weather_data.get("weather_description", "")
            if weather_desc:
                response_parts.append(f"In {location_display} {weather_desc}")
            # Store full weather data including forecast
            full_weather_data = weather_data
        
        # Get places information if needed
        places_data = None
        if needs_places:
            places_data = await self.places_agent.process({"location": location})
            if places_data.get("error"):
                # Check if it's a location not found error
                if "not found" in places_data.get("error", "").lower() or "could not find" in places_data.get("error", "").lower():
                    return {"response": "It doesn't know this place exist"}
                # If we have weather info, still return it
                if response_parts:
                    result = {"response": response_parts[0] + f" However, I couldn't find any tourist attractions in {location_display}."}
                    if full_weather_data:
                        result["weather_data"] = full_weather_data
                    return result
                return {"response": f"I couldn't find any tourist attractions in {location}."}
            
            if places_data.get("places"):
                places_list = places_data["places"][:5]
                if needs_weather and response_parts:
                    # Format: just pass the places without "And these are the places you can go"
                    # The frontend will handle the header
                    places_text = "\n".join(places_list)
                    # Remove trailing period from weather description if present
                    if response_parts[0].endswith('.'):
                        response_parts[0] = response_parts[0][:-1]
                    response_parts.append(f". And these are the places you can go:\n{places_text}")
                else:
                    # Format: "In {location} Places to visit:\n..."
                    places_text = "\n".join(places_list)
                    response_parts.append(f"In {location_display} these are the places you can go,\n{places_text}")
            else:
                if needs_weather and response_parts:
                    response_parts.append(f"However, I couldn't find any tourist attractions in {location_display}.")
                else:
                    response_parts.append(f"I couldn't find any tourist attractions in {location_display}.")
        
        # Join response parts appropriately
        result = {}
        if len(response_parts) == 1:
            result["response"] = response_parts[0]
        else:
            # When both weather and places, join with ". " (period and space)
            result["response"] = ". ".join(response_parts)
        
        # Add weather data if available
        if full_weather_data:
            result["weather_data"] = full_weather_data
            print(f"DEBUG: Adding weather_data to result: {bool(full_weather_data.get('forecast'))}")
        else:
            print("DEBUG: No full_weather_data")
            
        print(f"DEBUG: Final result keys: {result.keys()}")
        return result