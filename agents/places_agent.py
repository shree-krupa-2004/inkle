# agents/places_agent.py
import aiohttp
import json
from typing import Dict, Any, List
from .base_agent import BaseAgent

class PlacesAgent(BaseAgent):
    """Agent responsible for fetching information about places and attractions."""

    async def get_coordinates(self, location: str) -> Dict[str, float]:
        """Get coordinates for a location using Nominatim."""
        url = "https://nominatim.openstreetmap.org/search"
        params = {
            'q': location,
            'format': 'json',
            'limit': 1
        }
        headers = {
            'User-Agent': 'TourismApp/1.0 (your@email.com)'
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, headers=headers, timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data and len(data) > 0:
                            return {
                                'latitude': float(data[0]['lat']),
                                'longitude': float(data[0]['lon'])
                            }
                    return None
        except Exception as e:
            print(f"Error getting coordinates: {e}")
            return None
        
        return None

    async def get_places(self, lat: float, lon: float, radius: int = 10000) -> List[Dict[str, Any]]:
        """Get tourist attractions using Overpass API."""
        overpass_url = "https://overpass-api.de/api/interpreter"
        
        # Query for tourist attractions - use simpler query that's more reliable
        # Search for all tourism, historic, leisure, and amenity features
        overpass_query = f"""
        [out:json][timeout:30];
        (
          node["tourism"](around:{radius},{lat},{lon});
          way["tourism"](around:{radius},{lat},{lon});
          relation["tourism"](around:{radius},{lat},{lon});
          node["historic"](around:{radius},{lat},{lon});
          way["historic"](around:{radius},{lat},{lon});
          relation["historic"](around:{radius},{lat},{lon});
          node["leisure"](around:{radius},{lat},{lon});
          way["leisure"](around:{radius},{lat},{lon});
          relation["leisure"](around:{radius},{lat},{lon});
          node["amenity"](around:{radius},{lat},{lon});
          way["amenity"](around:{radius},{lat},{lon});
          relation["amenity"](around:{radius},{lat},{lon});
        );
        out center;
        """
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(overpass_url, data={'data': overpass_query}, timeout=30) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._process_osm_data(data)
                    else:
                        print(f"Overpass API returned status {response.status}")
        except Exception as e:
            print(f"Error getting places: {e}")
        
        return []

    def _process_osm_data(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process the OSM data into a list of places."""
        places = []
        
        # Tourism types to exclude (accommodation, etc.)
        excluded_types = {'hotel', 'hostel', 'motel', 'guest_house', 'apartment', 'camp_site', 
                         'caravan_site', 'alpine_hut', 'chalet', 'resort', 'information', 
                         'yes', 'school', 'kindergarten', 'university', 'college', 'hospital', 
                         'clinic', 'pharmacy', 'doctors', 'dentist', 'veterinary', 'bank', 'atm',
                         'restaurant', 'cafe', 'bar', 'pub', 'fast_food', 'food_court', 'biergarten',
                         'parking', 'fuel', 'toilets', 'post_office', 'police', 'fire_station',
                         'place_of_worship', 'drinking_water', 'bench', 'waste_basket'}
        
        for element in data.get('elements', []):
            if 'tags' not in element:
                continue
                
            name = element['tags'].get('name')
            if not name or name == 'Unnamed Location' or len(name.strip()) == 0:
                continue
            
            # Skip if name looks like an address, accommodation, or generic
            name_lower = name.lower()
            skip_words = ['pg', 'residency', 'hotel', 'hostel', 'lodge', 'apartment', 'flat', 
                         'parking', 'common park', 'block park', 'layout', 'sector', 'phase',
                         'street', 'road', 'avenue', 'residency', 'enclave', 'colony', 
                         'extension', 'main road', 'cross', 'stage', 'residential', 
                         'memorial', 'circle', 'junction', 'bus stop', 'railway']
            if any(word in name_lower for word in skip_words):
                # Allow if it's a very famous memorial/monument with tourism tag
                if 'memorial' in name_lower and place_type != 'attraction':
                    continue
                elif 'memorial' not in name_lower:
                    continue
            
            # Skip very generic numbered parks
            if any(name_lower.startswith(prefix) for prefix in ['1st ', '2nd ', '3rd ', '4th ', '1 ', '2 ', '3 ', '4 ', '77 ', '108 ']):
                if 'park' in name_lower or 'block' in name_lower:
                    continue
            
            # Skip places that have other major city names in them (likely from nearby cities)
            other_cities = ['mysore', 'chennai', 'hyderabad', 'mumbai', 'delhi', 'pune', 'kochi']
            if any(city in name_lower for city in other_cities):
                continue
            
            # Prioritize places with attraction-related keywords in name
            attraction_keywords = ['palace', 'museum', 'zoo', 'planetarium', 'fort', 'national park', 'botanical', 'heritage',
                                 'gallery', 'art gallery', 'science centre', 'science center', 'aquarium', 
                                 'temple', 'shrine', 'tower', 'cathedral', 'castle', 'wildlife', 'sanctuary']
            has_attraction_keyword = any(keyword in name_lower for keyword in attraction_keywords)
            
            place_type = element['tags'].get('tourism', '').lower()
            historic = element['tags'].get('historic', '').lower()
            leisure = element['tags'].get('leisure', '').lower()
            amenity = element['tags'].get('amenity', '').lower()
            
            # Check if it has a Wikipedia entry (indicates fame/importance)
            has_wikipedia = 'wikipedia' in element['tags'] or 'wikidata' in element['tags']

            #Skip parks/places with generic 2-3 letter names or abbreviations (ABC Park, AIR Park, etc.)
            # But allow if they have historic/tourism tags
            words = name.split()
            if len(words) > 0 and len(words[0]) <= 3 and words[0].isupper():
                if any(park_word in name_lower for park_word in ['park', 'lake', 'garden']):
                    # Only skip if it doesn't have a tourism/historic tag
                    if not place_type and not historic and not amenity:
                        continue
            
            # Include if it's a valid attraction type
            # Be VERY strict - prioritize tourism-tagged places
            is_attraction = (
                # Tourism type - highest priority
                place_type in {'museum', 'gallery', 'zoo', 'theme_park', 'aquarium', 'viewpoint',
                              'artwork', 'attraction'} or
                # Historic sites of significance
                historic in {'castle', 'palace', 'ruins', 'archaeological_site', 
                           'fort', 'tower', 'city_gate', 'battlefield'} or
                # Only very specific historic types with Wikipedia
                (historic in {'monument', 'memorial', 'shrine', 'temple'} and has_wikipedia) or
                # Major parks/gardens only - must have attraction keyword AND be long name
                (leisure in {'park', 'garden', 'nature_reserve'} and 
                 has_attraction_keyword and len(name) > 25) or
                # Only major stadiums and water parks
                (leisure in {'stadium', 'water_park'} and place_type == 'attraction') or
                # Cultural amenities
                amenity in {'planetarium', 'theatre', 'arts_centre'}
            )
            
            if is_attraction or (has_attraction_keyword and has_wikipedia):
                # Calculate priority score - heavily favor tourism-tagged and Wikipedia entries
                priority = 0
                if has_wikipedia:
                    priority += 5  # Wikipedia = famous
                if place_type in {'museum', 'gallery', 'zoo', 'aquarium', 'theme_park', 'attraction'}:
                    priority += 4  # Tourism tag = very important
                if has_attraction_keyword:
                    priority += 3
                if historic in {'castle', 'palace', 'fort', 'ruins'}:
                    priority += 3
                if len(name) > 30:  # Longer, more descriptive names
                    priority += 2
                
                # Determine category for display
                category = 'Attraction'
                if place_type == 'museum' or 'museum' in name_lower:
                    category = 'Museum'
                elif place_type == 'gallery' or 'gallery' in name_lower:
                    category = 'Gallery'
                elif historic in {'palace', 'castle', 'fort'}:
                    category = 'Historical'
                elif historic in {'temple', 'shrine'} or 'temple' in name_lower:
                    category = 'Religious'
                elif place_type == 'zoo' or 'zoo' in name_lower:
                    category = 'Wildlife'
                elif place_type == 'aquarium' or 'aquarium' in name_lower:
                    category = 'Aquarium'
                elif leisure in {'park', 'garden'} or 'garden' in name_lower or 'park' in name_lower:
                    category = 'Nature'
                elif amenity in {'planetarium', 'theatre', 'arts_centre'}:
                    category = 'Cultural'
                    
                places.append({
                    'name': name,
                    'type': place_type or historic or leisure or amenity or 'attraction',
                    'category': category,
                    'tags': element['tags'],
                    'priority': priority
                })
        
        # Remove duplicates, prioritize places with attraction keywords, then sort by name
        seen = set()
        unique_places = []
        for place in places:
            if place['name'] not in seen:
                seen.add(place['name'])
                unique_places.append(place)
        
        # Sort by priority (keyword matches first), then by name
        unique_places.sort(key=lambda x: (-x.get('priority', 0), x['name']))
        return unique_places[:5]

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process the places request."""
        location = input_data.get('location')
        if not location:
            return {"error": "No location provided"}
        
        # Get coordinates for the location
        coordinates = await self.get_coordinates(location)
        if not coordinates:
            return {"error": f"Could not find coordinates for {location}. Location not found."}
        
        # Get places data
        places = await self.get_places(
            coordinates['latitude'], 
            coordinates['longitude']
        )
        
        if not places:
            return {"error": "No tourist attractions found"}
        
        # Format the response
        return {
            "location": location,
            "places": [place['name'] for place in places]
        }