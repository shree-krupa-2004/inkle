# main.py
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from agents.tourism_agent import TourismAgent
import uvicorn

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

class UserRequest(BaseModel):
    message: str

class TourismResponse(BaseModel):
    response: str
    weather_data: dict = None

# Initialize the tourism agent
tourism_agent = TourismAgent()

@app.get("/")
async def root():
    """Serve the web UI."""
    return FileResponse("static/index.html")

@app.get("/api")
async def api_info():
    """Root endpoint with API information."""
    return {
        "message": "Tourism AI Agent API",
        "endpoints": {
            "/ask": "POST - Send tourism queries (weather, places to visit)",
            "/docs": "GET - Interactive API documentation"
        },
        "example": {
            "url": "/ask",
            "method": "POST",
            "body": {
                "message": "I'm going to go to Bangalore, what is the temperature there?"
            }
        }
    }

@app.post("/ask", response_model=TourismResponse)
async def ask_tourism_agent(request: UserRequest):
    """
    Endpoint to handle user queries about tourism information.
    """
    try:
        response = await tourism_agent.process({"message": request.message})
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)