// API Configuration
const API_BASE_URL = 'http://localhost:8002';

// DOM Elements
const queryForm = document.getElementById('queryForm');
const userQueryInput = document.getElementById('userQuery');
const submitBtn = document.getElementById('submitBtn');
const responseSection = document.getElementById('responseSection');
const exampleChips = document.querySelectorAll('.example-chip');

// Event Listeners
queryForm.addEventListener('submit', handleSubmit);

exampleChips.forEach(chip => {
    chip.addEventListener('click', () => {
        const query = chip.getAttribute('data-query');
        userQueryInput.value = query;
        handleSubmit(new Event('submit'));
    });
});

// Handle form submission
async function handleSubmit(e) {
    e.preventDefault();

    const query = userQueryInput.value.trim();
    if (!query) return;

    // Update UI to loading state
    setLoadingState(true);
    displayQuery(query);

    try {
        const response = await fetch(`${API_BASE_URL}/ask`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: query })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        console.log('Received data:', data); // DEBUG
        console.log('Weather data:', data.weather_data); // DEBUG
        displayResponse(data.response, data.weather_data);

    } catch (error) {
        console.error('Error:', error);
        displayError('Failed to connect to the server. Please make sure the backend is running.');
    } finally {
        setLoadingState(false);
    }
}

// Display user query
function displayQuery(query) {
    const queryHtml = `
        <div class="response-content">
            <div class="query-display">
                <strong>Your Query:</strong> "${query}"
            </div>
            <div class="loading-placeholder">
                <div class="loading-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
                <p style="margin-top: 12px; color: var(--text-secondary);">Thinking...</p>
            </div>
        </div>
    `;
    responseSection.innerHTML = queryHtml;
}

// Display response
function displayResponse(response, weatherData) {
    // Parse the response and format it nicely
    const formattedResponse = formatResponse(response, weatherData);

    const responseHtml = `
        <div class="response-content">
            <div class="query-display">
                <strong>Your Query:</strong> "${userQueryInput.value}"
            </div>
            <div class="answer-display">
                ${formattedResponse}
            </div>
        </div>
    `;
    responseSection.innerHTML = responseHtml;
}

// Format response text
function formatResponse(text, data) {
    console.log('=== FORMAT RESPONSE DEBUG ===');
    console.log('Text:', text);
    console.log('Data:', data);
    console.log('Data type:', typeof data);
    console.log('Has forecast?:', data && data.forecast);
    console.log('Forecast length:', data && data.forecast && data.forecast.length);

    let formatted = '';

    // Check if we have weather forecast data
    if (data && data.forecast && data.forecast.length > 0) {
        console.log('✅ SHOWING WEATHER!');
        formatted += '<div class="weather-response">';

        // Extract weather text (everything before "And these are the places")
        let weatherText = text;
        if (text.includes('. And these are the places')) {
            weatherText = text.split('. And these are the places')[0].trim();
        }

        // Current weather
        formatted += `<div class="current-weather">
            <h3>🌤️ Current Weather</h3>
            <p>${weatherText}</p>
        </div>`;

        // 7-day forecast
        formatted += '<div class="forecast-section"><h3>📅 7-Day Forecast</h3><div class="forecast-grid">';

        data.forecast.forEach((day, index) => {
            const icon = getWeatherIcon(day.weather_code);
            const date = formatDate(day.date);
            const isToday = index === 0;

            formatted += `
                <div class="forecast-card ${isToday ? 'today' : ''}">
                    <div class="forecast-date">${isToday ? 'Today' : date}</div>
                    <div class="forecast-icon">${icon}</div>
                    <div class="forecast-temps">
                        <span class="temp-high">↑${Math.round(day.temp_max)}°</span>
                        <span class="temp-low">↓${Math.round(day.temp_min)}°</span>
                    </div>
                    <div class="forecast-precip">💧 ${day.precipitation_probability}%</div>
                </div>
            `;
        });

        formatted += '</div></div></div>';
    } else {
        console.log('❌ NO WEATHER - Data:', data);
    }

    // Check if text contains places list
    if (text.includes('\n')) {
        const parts = text.split('\n');
        let inList = false;
        let listItems = [];

        parts.forEach((part, index) => {
            const trimmed = part.trim();

            // Check if this is the start of a places list
            if (trimmed.includes('these are the places you can go')) {
                if (listItems.length > 0) {
                    formatted += '<div class="places-grid">' + listItems.join('') + '</div>';
                    listItems = [];
                    inList = false;
                }
                formatted += '<div class="places-header"><h3>📍 Places to Visit</h3></div>';
                inList = true;
            }
            // Check if this line looks like a place name
            else if (inList && trimmed && !trimmed.toLowerCase().startsWith('in ') && !trimmed.toLowerCase().includes('currently') && !trimmed.toLowerCase().includes('these are')) {
                // Determine category based on name
                let category = 'Attraction';
                let icon = '🏛️';
                const lowerName = trimmed.toLowerCase();

                if (lowerName.includes('palace') || lowerName.includes('fort') || lowerName.includes('castle')) {
                    category = 'Historical';
                    icon = '🏰';
                } else if (lowerName.includes('museum')) {
                    category = 'Museum';
                    icon = '🖼️';
                } else if (lowerName.includes('temple') || lowerName.includes('shrine')) {
                    category = 'Religious';
                    icon = '🕌';
                } else if (lowerName.includes('garden') || lowerName.includes('park') || lowerName.includes('botanical')) {
                    category = 'Nature';
                    icon = '🌳';
                } else if (lowerName.includes('zoo') || lowerName.includes('wildlife')) {
                    category = 'Wildlife';
                    icon = '🦁';
                } else if (lowerName.includes('aquarium')) {
                    category = 'Aquarium';
                    icon = '🐠';
                } else if (lowerName.includes('gallery') || lowerName.includes('art')) {
                    category = 'Gallery';
                    icon = '🎨';
                }

                listItems.push(`
                    <div class="place-card">
                        <div class="place-icon">${icon}</div>
                        <div class="place-info">
                            <div class="place-name">${trimmed}</div>
                            <span class="place-category ${category.toLowerCase()}">${category}</span>
                        </div>
                    </div>
                `);
            }
            // Regular text (only if not in list and not weather-related)
            else if (trimmed && !inList && !trimmed.toLowerCase().includes('currently') && !trimmed.toLowerCase().includes('°c')) {
                if (listItems.length > 0) {
                    formatted += '<div class="places-grid">' + listItems.join('') + '</div>';
                    listItems = [];
                    inList = false;
                }
                formatted += '<p>' + trimmed + '</p>';
            }
        });

        // Handle any remaining list items
        if (listItems.length > 0) {
            formatted += '<div class="places-grid">' + listItems.join('') + '</div>';
        }

        return formatted || '<p>' + text + '</p>';
    }

    return formatted + '<p>' + text + '</p>';
}

// Helper function to get weather icon based on WMO code
function getWeatherIcon(code) {
    // Simplified mapping for common weather codes
    switch (code) {
        case 0: return '☀️'; // Clear sky
        case 1:
        case 2:
        case 3: return '🌤️'; // Mainly clear, partly cloudy, overcast
        case 45:
        case 48: return '🌫️'; // Fog and depositing rime fog
        case 51:
        case 53:
        case 55: return '🌧️'; // Drizzle: Light, moderate, and dense intensity
        case 56:
        case 57: return '🌨️'; // Freezing Drizzle: Light and dense intensity
        case 61:
        case 63:
        case 65: return '☔'; // Rain: Slight, moderate and heavy intensity
        case 66:
        case 67: return '🧊🌧️'; // Freezing Rain: Light and heavy intensity
        case 71:
        case 73:
        case 75: return '❄️'; // Snow fall: Slight, moderate, and heavy intensity
        case 77: return '🌨️'; // Snow grains
        case 80:
        case 81:
        case 82: return '⛈️'; // Rain showers: Slight, moderate, and violent
        case 85:
        case 86: return '🌨️'; // Snow showers slight and heavy
        case 95: return '⚡'; // Thunderstorm: Slight or moderate
        case 96:
        case 99: return '🌩️'; // Thunderstorm with slight and heavy hail
        default: return '❓'; // Unknown
    }
}

// Helper function to format date
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
}

// Display error
function displayError(message) {
    const errorHtml = `
        <div class="response-content">
            <div class="error-message">
                <strong>⚠️ Error</strong><br>
                ${message}
            </div>
        </div>
    `;
    responseSection.innerHTML = errorHtml;
}

// Set loading state
function setLoadingState(isLoading) {
    if (isLoading) {
        submitBtn.disabled = true;
        submitBtn.classList.add('loading');
        submitBtn.innerHTML = `
            <div class="loading-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
        `;
    } else {
        submitBtn.disabled = false;
        submitBtn.classList.remove('loading');
        submitBtn.innerHTML = `
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <line x1="22" y1="2" x2="11" y2="13"></line>
                <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
            </svg>
        `;
    }
}
