# Current Weather

A small Flask app that finds a city with OpenWeatherMap and displays its current weather.

## Setup

1. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and set `OPENWEATHERMAP_API_KEY` to an API key from OpenWeatherMap.

4. Set the key in your PowerShell session and run the app:

   ```powershell
   $env:OPENWEATHERMAP_API_KEY = "your_api_key_here"
   python run.py
   ```

Open `http://127.0.0.1:5000/`. The app uses the geocoding endpoint first, then requests current conditions for the selected coordinates. Temperatures are shown in Celsius.

## Tests

```powershell
pytest
```
