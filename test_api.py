import asyncio
import aiohttp
import json

async def test_api():
    """Test the tourism API with sample queries."""
    BASE_URL = "http://127.0.0.1:8001"
    url = BASE_URL + "/ask"
    test_cases = [
        "I'm going to go to Bangalore, what is the temperature there?",
        "I'm going to go to Bangalore, what are some places I can visit?",
        "I'm going to go to Bangalore, what is the temperature there and what are some places I can visit?",
        "What's the weather like in Paris?",
        "Show me tourist attractions in Tokyo"
    ]
    
    async with aiohttp.ClientSession() as session:
        for query in test_cases:
            print(f"\nTesting query: {query}")
            data = {"message": query}
            try:
                async with session.post(url, json=data) as response:
                    result = await response.json()
                    print("Response:", json.dumps(result, indent=2))
                    await asyncio.sleep(1)  # Add a small delay between requests
            except Exception as e:
                print(f"Error testing query '{query}': {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_api())
