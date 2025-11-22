import asyncio
from agents.tourism_agent import TourismAgent

async def verify_system():
    agent = TourismAgent()
    
    examples = [
        # Example 1
        "I’m going to go to Bangalore, let’s plan my trip.",
        # Example 2
        "I’m going to go to Bangalore, what is the temperature there",
        # Example 3
        "I’m going to go to Bangalore, what is the temperature there? And what are the places I can visit?",
        # Error Case
        "I want to go to NonExistentPlace12345"
    ]
    
    print("--- Starting Verification ---")
    for query in examples:
        print(f"\nInput: {query}")
        response = await agent.process({"message": query})
        print(f"Output:\n{response.get('response', response)}")
    print("\n--- Verification Complete ---")

if __name__ == "__main__":
    asyncio.run(verify_system())
