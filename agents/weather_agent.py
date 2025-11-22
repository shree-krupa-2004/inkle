# agents/weather_agent.py
import aiohttp
import asyncio
import json
import logging
from typing import Dict, Any, Optional
from .base_agent import BaseAgent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WeatherAgent(BaseAgent):
    """Agent responsible for fetching weather information."""
    
    async def get_coordinates(self, location: str) -> Dict[str, Any]:
        """Get coordinates for a location using Nominatim API."""
        url = "https://nominatim.openstreetmap.org/search"
        params = {
            "q": location,
            "format": "json",
            "limit": 1
        }
        headers = {
            "User-Agent": "TourismApp/1.0 (your@email.com)"
        }
        
        logger.info(f"Fetching coordinates for location: {location}")
        logger.debug(f"Request URL: {url}?{'&'.join([f'{k}={v}' for k, v in params.items()])}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, headers=headers, timeout=10) as response:
                    response_text = await response.text()
                    logger.debug(f"Geocoding response status: {response.status}")
                    logger.debug(f"Geocoding response: {response_text[:500]}")
                    
                    if response.status != 200:
                        error_msg = f"Geocoding API error: {response.status} - {response_text}"
                        logger.error(error_msg)
                        return {"error": error_msg}
                    
                    try:
                        data = await response.json()
                        if not data or len(data) == 0:
                            error_msg = f"No results found for location: {location}"
                            logger.warning(error_msg)
                            return {"error": "Location not found"}
                        
                        result = data[0]
                        logger.debug(f"Found coordinates: {result}")
                        return {
                            "latitude": float(result["lat"]),
                            "longitude": float(result["lon"]),
                            "display_name": result.get("display_name", location),
                            "country": result.get("address", {}).get("country", ""),
                        }
                    except json.JSONDecodeError as e:
                        error_msg = f"Failed to parse geocoding response: {e}"
                        logger.error(f"{error_msg}. Response: {response_text}")
                        return {"error": error_msg}
                    except (KeyError, IndexError) as e:
                        error_msg = f"Unexpected response format from geocoding service: {e}"
                        logger.error(f"{error_msg}. Response: {data}")
                        return {"error": "Unexpected response from geocoding service"}
                        
        except asyncio.TimeoutError:
            error_msg = "Geocoding service request timed out"
            logger.error(error_msg)
            return {"error": error_msg}
        except aiohttp.ClientError as e:
            error_msg = f"Network error while fetching coordinates: {str(e)}"
            logger.error(error_msg)
            return {"error": error_msg}
        except Exception as e:
            error_msg = f"Unexpected error while getting coordinates: {str(e)}"
            logger.exception(error_msg)
            return {"error": "An unexpected error occurred while getting coordinates"}
    
    async def get_weather(self, lat: float, lon: float) -> Dict[str, Any]:
        """Get weather data from Open-Meteo API."""
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,precipitation_probability,weather_code,wind_speed_10m,wind_direction_10m",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "timezone": "auto",
            "forecast_days": 7
        }
        
        logger.info(f"Fetching weather data for coordinates: lat={lat}, lon={lon}")
        full_url = f"{url}?{'&'.join([f'{k}={v}' for k, v in params.items()])}"
        logger.debug(f"Request URL: {full_url}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=10) as response:
                    logger.debug(f"Response status: {response.status}")
                    logger.debug(f"Response headers: {dict(response.headers)}")
                    
                    if response.status != 200:
                        response_text = await response.text()
                        error_msg = f"API error: {response.status} - {response_text}"
                        logger.error(error_msg)
                        return {"error": f"Weather service returned status {response.status}"}
                    
                    try:
                        data = await response.json()
                        logger.debug(f"Response text: {str(data)[:1000]}")
                        logger.debug(f"Parsed JSON data type: {type(data)}")
                        logger.debug(f"Parsed JSON data keys: {data.keys() if isinstance(data, dict) else 'Not a dict'}")
                        
                        if not data:
                            error_msg = "Empty response from weather API"
                            logger.error(error_msg)
                            return {"error": error_msg}
                        
                        if "current" not in data:
                            error_msg = f"Missing 'current' in response. Available keys: {data.keys()}"
                            logger.error(error_msg)
                            return {"error": "Invalid response from weather service"}
                        
                        current = data.get("current", {})
                        current_units = data.get("current_units", {})
                        logger.debug(f"Current weather data: {current}")
                        
                        if not current:
                            error_msg = "No current weather data available"
                            logger.error(error_msg)
                            return {"error": error_msg}
                        
                        weather_code = current.get("weather_code", 0)
                        weather_description = self._get_weather_description(weather_code)
                        
                        # Process daily forecast data
                        daily_forecast = []
                        if "daily" in data and data["daily"]:
                            daily = data["daily"]
                            dates = daily.get("time", [])
                            max_temps = daily.get("temperature_2m_max", [])
                            min_temps = daily.get("temperature_2m_min", [])
                            weather_codes = daily.get("weather_code", [])
                            precip_probs = daily.get("precipitation_probability_max", [])
                            
                            for i in range(min(len(dates), 7)):
                                daily_forecast.append({
                                    "date": dates[i],
                                    "temp_max": max_temps[i] if i < len(max_temps) else None,
                                    "temp_min": min_temps[i] if i < len(min_temps) else None,
                                    "weather_code": weather_codes[i] if i < len(weather_codes) else 0,
                                    "weather_description": self._get_weather_description(weather_codes[i]) if i < len(weather_codes) else "",
                                    "precipitation_probability": precip_probs[i] if i < len(precip_probs) else 0
                                })
                        
                        result = {
                            "temperature": current.get("temperature_2m"),
                            "apparent_temperature": current.get("apparent_temperature"),
                            "humidity": current.get("relative_humidity_2m"),
                            "precipitation": current.get("precipitation"),
                            "precipitation_probability": current.get("precipitation_probability", 0),
                            "weather_code": weather_code,
                            "weather_description": weather_description,
                            "wind_speed": current.get("wind_speed_10m"),
                            "wind_direction": current.get("wind_direction_10m"),
                            "is_day": current.get("is_day"),
                            "time": current.get("time"),
                            "forecast": daily_forecast,
                            "units": {
                                "temperature_2m": current_units.get("temperature_2m", "°C"),
                                "apparent_temperature": current_units.get("apparent_temperature", "°C"),
                                "wind_speed_10m": current_units.get("wind_speed_10m", "km/h"),
                                "precipitation": current_units.get("precipitation", "mm"),
                                "relative_humidity_2m": current_units.get("relative_humidity_2m", "%"),
                                "precipitation_probability": current_units.get("precipitation_probability", "%")
                            },
                            "error": None,
                            "raw_data": data
                        }
                        
                        logger.debug(f"Weather data retrieved: {result}")
                        return result
                        
                    except json.JSONDecodeError as e:
                        error_msg = f"Failed to parse weather API response: {e}"
                        logger.error(error_msg)
                        return {"error": "Invalid response from weather service"}
                    except Exception as e:
                        error_msg = f"Error processing weather data: {str(e)}"
                        logger.exception(error_msg)
                        return {"error": "Error processing weather data"}
                        
        except asyncio.TimeoutError:
            error_msg = "Request to weather service timed out"
            logger.error(error_msg)
            return {"error": "Weather service is currently unavailable. Please try again later."}
        except aiohttp.ClientError as e:
            error_msg = f"Network error while fetching weather data: {str(e)}"
            logger.error(error_msg)
            return {"error": "Unable to connect to weather service. Please check your internet connection."}
        except Exception as e:
            error_msg = f"Unexpected error while fetching weather data: {str(e)}"
            logger.exception(error_msg)
            return {"error": "An unexpected error occurred while fetching weather data"}
    
    def _get_weather_description(self, weather_code: int) -> str:
        """Convert weather code to human-readable description."""
        weather_codes = {
            0: "clear sky",
            1: "mainly clear",
            2: "partly cloudy",
            3: "overcast",
            45: "foggy",
            48: "depositing rime fog",
            51: "light drizzle",
            53: "moderate drizzle",
            55: "dense drizzle",
            56: "light freezing drizzle",
            57: "dense freezing drizzle",
            61: "slight rain",
            63: "moderate rain",
            65: "heavy rain",
            66: "light freezing rain",
            67: "heavy freezing rain",
            71: "slight snow fall",
            73: "moderate snow fall",
            75: "heavy snow fall",
            77: "snow grains",
            80: "slight rain showers",
            81: "moderate rain showers",
            82: "violent rain showers",
            85: "slight snow showers",
            86: "heavy snow showers",
            95: "thunderstorm",
            96: "thunderstorm with slight hail",
            99: "thunderstorm with heavy hail"
        }
        return weather_codes.get(weather_code, "unknown weather conditions")
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process weather request."""
        try:
            location = input_data.get("location", "").strip()
            if not location:
                logger.warning("No location provided in input data")
                return {"error": "No location provided. Please specify a location."}
            
            logger.info(f"Processing weather request for location: {location}")
            
            # Get coordinates first
            logger.debug("Fetching coordinates...")
            coords = await self.get_coordinates(location)
            if "error" in coords:
                error_msg = f"Could not find coordinates for location: {location} - {coords['error']}"
                logger.warning(error_msg)
                return {"error": "Could not find the specified location. Please check the name and try again."}
            
            logger.info(f"Found coordinates for {location}: {coords.get('latitude')}, {coords.get('longitude')}")
            
            # Get weather data
            logger.info("Fetching weather data...")
            weather_data = await self.get_weather(coords["latitude"], coords["longitude"])
            
            # Log the complete weather data for debugging
            logger.info(f"Raw weather data keys: {list(weather_data.keys()) if isinstance(weather_data, dict) else type(weather_data)}")
            logger.info(f"Weather data error key: {weather_data.get('error') if isinstance(weather_data, dict) else 'Not a dict'}")
            
            if "error" in weather_data and weather_data.get("error") is not None:
                error_msg = f"Weather data error for {location}: {weather_data['error']}"
                logger.error(error_msg)
                return {"error": f"Could not fetch weather data: {weather_data['error']}"}
            
            # Format the response
            try:
                temp = weather_data.get("temperature")
                precip_prob = weather_data.get("precipitation_probability", 0)
                units = weather_data.get("units", {})
                
                # Format values with units
                def format_value(value, unit=""):
                    if value is None:
                        return "N/A"
                    try:
                        if isinstance(value, (int, float)):
                            return f"{round(float(value))}{unit}" if unit else str(round(float(value)))
                        return f"{value}{unit}" if unit else str(value)
                    except (ValueError, TypeError):
                        return str(value)
                
                # Get location name from coordinates or use the input
                location_name = coords.get("display_name", location)
                if "," in location_name:
                    location_name = location_name.split(",")[0].strip()
                
                # Build response in the format: "In {location} it's currently {temp}°C with a chance of {precip_prob}% to rain."
                temperature_str = format_value(temp, units.get('temperature_2m', '°C'))
                # Remove the unit if it's already in the value
                if '°C' in temperature_str:
                    temperature_str = temperature_str.replace('°C', '').strip()
                
                precip_prob_int = int(round(float(precip_prob))) if precip_prob is not None else 0
                
                response = {
                    "location": location_name,
                    "temperature": temperature_str,
                    "temperature_celsius": int(round(float(temp))) if temp is not None else None,
                    "precipitation_probability": precip_prob_int,
                    "weather_description": f"it's currently {temperature_str}°C with a chance of {precip_prob_int}% to rain.",
                    "error": None
                }
                
                logger.info(f"Successfully processed weather request for {location_name}")
                return response
                
            except Exception as e:
                logger.exception(f"Error formatting weather response for {location}")
                logger.debug(f"Weather data that caused error: {weather_data}")
                return {"error": "Error processing weather data. Please try again."}
                
        except Exception as e:
            logger.exception(f"Unexpected error in process(): {str(e)}")
            return {"error": "An unexpected error occurred while processing your request. Please try again later."}
    
    def _get_wind_direction(self, degrees: float) -> str:
        """Convert wind direction in degrees to compass direction."""
        if degrees is None:
            return ""
            
        try:
            degrees = float(degrees)
            directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE',
                         'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
            index = round(degrees / (360. / len(directions))) % len(directions)
            return directions[index]
        except (ValueError, TypeError):
            return ""