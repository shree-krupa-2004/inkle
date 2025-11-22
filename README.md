# 🌍 Tourism AI Agent

A smart, multi-agent AI system that helps users discover tourist destinations and check weather conditions using natural language.

![Tourism AI Agent Web UI](https://i.imgur.com/placeholder.png)
*(Note: Replace with actual screenshot path if available)*

## ✨ Features

- **🤖 Multi-Agent Architecture**:
  - **Tourism Agent**: Orchestrates the workflow and understands user intent.
  - **Weather Agent**: Fetches real-time weather and 7-day forecasts using Open-Meteo API.
  - **Places Agent**: Discovers famous tourist attractions using Overpass API (OpenStreetMap).

- **📍 Smart Location Search**:
  - Finds top-rated tourist attractions within a 10km radius.
  - Filters for "famous" places using Wikipedia tags and popularity metrics.
  - Excludes generic locations (residential parks, bus stops) for high-quality results.

- **🌤️ Comprehensive Weather Info**:
  - Real-time current weather conditions.
  - 7-day forecast with daily highs/lows and rain probability.
  - Visual weather icons and detailed descriptions.

- **🎨 Modern Web Interface**:
  - Beautiful dark-themed UI with glassmorphism effects.
  - Responsive grid layout for places and weather cards.
  - Category-based badging for attractions (🏰 Historical, 🌳 Nature, 🖼️ Museum, etc.).

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- `pip` (Python package manager)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd inklee
   ```

2. **Install dependencies**:
   ```bash
   pip install fastapi uvicorn aiohttp requests pydantic python-dotenv beautifulsoup4
   ```

### Running the Application

1. **Start the server**:
   ```bash
   python main.py
   ```
   The server will start at `http://0.0.0.0:8002`.

2. **Open the Web UI**:
   Open your browser and navigate to:
   [http://localhost:8002](http://localhost:8002)

## 💡 Usage

Simply type your query in natural language!

**Examples:**
- *"Places to visit in Bangalore and weather there"*
- *"What is the weather in Paris?"*
- *"Tourist attractions in Mysore"*
- *"I want to go to Chennai"*

## 🛠️ Tech Stack

- **Backend**: Python, FastAPI, Uvicorn
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **APIs**: 
  - Open-Meteo (Weather)
  - Overpass/OpenStreetMap (Places)
  - Nominatim (Geocoding)

## 📂 Project Structure

```
inklee/
├── agents/
│   ├── tourism_agent.py   # Main orchestrator
│   ├── weather_agent.py   # Weather data handler
│   └── places_agent.py    # Tourist attraction finder
├── static/
│   ├── index.html         # Main UI
│   ├── style.css          # Core styles
│   ├── places.css         # Places card styles
│   ├── forecast.css       # Weather card styles
│   └── script.js          # Frontend logic
└── main.py                # FastAPI server entry point
```

## 📝 License

This project is open-source and available for personal and educational use.
