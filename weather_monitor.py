
import os
import time
import json
import csv
import logging
import hashlib
import requests
from datetime import datetime, timezone
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderUnavailable

# =========================
# CONFIGURATION
# =========================
# API Key from environment variable
API_KEY = os.environ.get("OPENWEATHER_API_KEY")

LOCATIONS = [
    "Bauchi, Bauchi, Nigeria",
"Azare, Bauchi, Nigeria",
"Gombe, Gombe, Nigeria",
"Kumo, Gombe, Nigeria",
"Gusau, Zamfara, Nigeria",
"Mubi, Adamawa, Nigeria",
"Jimeta, Adamawa, Nigeria",
"Gboko, Benue, Nigeria",
"Otukpo, Benue, Nigeria",
"Katsina-Ala, Benue, Nigeria",
"Bida, Niger, Nigeria",
"Suleja, Niger, Nigeria",
"Kontagora, Niger, Nigeria",
"Agaie, Niger, Nigeria",
"Tambuwal, Sokoto, Nigeria",
"Wurno, Sokoto, Nigeria",
"Wukari, Taraba, Nigeria",
"Gembu, Taraba, Nigeria",
"Onitsha, Anambra, Nigeria",
"Ekwulobia, Anambra, Nigeria",
"Ihiala, Anambra, Nigeria",
"Ohafia, Abia, Nigeria",
"Arochukwu, Abia, Nigeria",
"Zaria, Kaduna, Nigeria",
"Kafanchan, Kaduna, Nigeria",
"Funtua, Katsina, Nigeria",
"Daura, Katsina, Nigeria",
"Dutsin-Ma, Katsina, Nigeria",
"Argungu, Kebbi, Nigeria",
"Yauri, Kebbi, Nigeria",
"Offa, Kwara, Nigeria",
"Jebba, Kwara, Nigeria",
"Lagos Island, Lagos, Nigeria",
"Ikorodu, Lagos, Nigeria",
"Lekki, Lagos, Nigeria",
"Surulere, Lagos, Nigeria",
"Apapa, Lagos, Nigeria",
"Oyo, Oyo, Nigeria",
"Saki, Oyo, Nigeria",
"Eruwa, Oyo, Nigeria",
"Ilesa, Osun, Nigeria",
"Ede, Osun, Nigeria",
"Iwo, Osun, Nigeria",
"Ikirun, Osun, Nigeria",
"Ilaro, Ogun, Nigeria",
"Otta, Ogun, Nigeria",
"Ijebu-Igbo, Ogun, Nigeria",
"Okitipupa, Ondo, Nigeria",
"Hadejia, Jigawa, Nigeria",
"Gumel, Jigawa, Nigeria",
"Kazaure, Jigawa, Nigeria",
"Okrika, Rivers, Nigeria",
"Degema, Rivers, Nigeria",
"Eleme, Rivers, Nigeria",
"Omoku, Rivers, Nigeria",
"Pankshin, Plateau, Nigeria",
"Shendam, Plateau, Nigeria",
"Sapele, Delta, Nigeria",
"Agbor, Delta, Nigeria",
"Abraka, Delta, Nigeria",
"Ozoro, Delta, Nigeria",
"Uromi, Edo, Nigeria",
"Orlu, Imo, Nigeria",
"Oguta, Imo, Nigeria",
"Nkwerre, Imo, Nigeria",
"Onueke, Ebonyi, Nigeria",
"Nkalagu, Ebonyi, Nigeria",
"Ugep, Cross River, Nigeria",
"Ikom, Cross River, Nigeria",
"Wuse, Abuja, Nigeria",
"Kubwa, Abuja, Nigeria",
"Gwagwalada, Abuja, Nigeria",
"Potiskum, Yobe, Nigeria",
"Gashua, Yobe, Nigeria",
"Nguru, Yobe, Nigeria",
"Biu, Borno, Nigeria",
"Gwoza, Borno, Nigeria",
"Okene, Kogi, Nigeria",
"Ankpa, Kogi, Nigeria",
"Idah, Kogi, Nigeria",
"Keffi, Nasarawa, Nigeria",
"Brass, Bayelsa, Nigeria",
"Sagbama, Bayelsa, Nigeria",
"Eket, Akwa Ibom, Nigeria",
"Abak, Akwa Ibom, Nigeria"
"Ilesa, Osun, Nigeria",
 "Ikorodu, Lagos, Nigeria",
 "Ota, Ogun, Nigeria",
 "Ikere-Ekiti, Ekiti, Nigeria",
 "Sapele, Delta, Nigeria",
 "Eket, Akwa Ibom, Nigeria",
 "Ikom, Cross River, Nigeria",
 "Orlu, Imo, Nigeria",
 "Ohafia, Abia, Nigeria",
 "Onitsha, Anambra, Nigeria",
 "Bauchi, Bauchi, Nigeria",
 "Gombe, Gombe, Nigeria",
 "Gusau, Zamfara, Nigeria",
 "Zaria, Kaduna, Nigeria",
 "Bida, Niger, Nigeria"
    ]

# Cache settings
LOCATION_CACHE_FILE = "location_cache.json"
FORECAST_CACHE_FILE = "forecast_cache.json"
WEATHER_DATA_FILE = "weather_data.json"
HISTORICAL_DATA_FILE = "historical_data.json"
HISTORICAL_DATA_CSV_FILE = "historical_data.csv"
FORECAST_REFRESH_INTERVAL = 7200  # 2 hours

# =========================
# LOGGING SETUP
# =========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# =========================
# UTILITIES
# =========================
def hash_locations(locations):
    """Generate a SHA256 hash of the sorted locations list."""
    return hashlib.sha256("|".join(sorted(locations)).encode()).hexdigest()

def load_json(path):
    """Load JSON data from a file, returning an empty dict if it doesn't exist."""
    if os.path.exists(path):
        try:
            with open(path, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            logging.error(f"Failed to decode JSON from {path}. Returning empty dict.")
    return {}

def save_json(path, data):
    """Save data to a JSON file."""
    try:
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        logging.error(f"Failed to save JSON to {path}: {e}")

def load_historical_data():
    """Load historical data from file, returning an empty list if it doesn't exist."""
    if os.path.exists(HISTORICAL_DATA_FILE):
        try:
            with open(HISTORICAL_DATA_FILE, "r") as f:
                data = json.load(f)
                # Ensure it's a list
                if isinstance(data, list):
                    return data
                else:
                    logging.warning(f"{HISTORICAL_DATA_FILE} is not a list. Resetting to empty list.")
                    return []
        except json.JSONDecodeError:
            logging.error(f"Failed to decode JSON from {HISTORICAL_DATA_FILE}. Returning empty list.")
            return []
    return []

def save_historical_csv(historical_data):
    """Convert historical JSON data to CSV format and save to file."""
    try:
        with open(HISTORICAL_DATA_CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow([
                "timestamp", "place", "temp", "feels_like", "humidity", 
                "wind_speed", "clouds", "description", "rain_probability", "risk",
                "precipitation", "aqi", "uv_index"
            ])
            
            # Flatten nested structure: each location in each snapshot becomes a row
            for snapshot in historical_data:
                timestamp = snapshot.get("generated_at", "")
                locations = snapshot.get("locations", [])
                
                for location in locations:
                    writer.writerow([
                        timestamp,
                        location.get("place", ""),
                        location.get("temp", ""),
                        location.get("feels_like", ""),
                        location.get("humidity", ""),
                        location.get("wind_speed", ""),
                        location.get("clouds", ""),
                        location.get("description", ""),
                        location.get("rain_probability", ""),
                        location.get("risk", ""),
                        location.get("precipitation", ""),
                        location.get("aqi", ""),
                        location.get("uv_index", "")
                    ])
        
        logging.info(f"Historical data exported to {HISTORICAL_DATA_CSV_FILE}")
    except Exception as e:
        logging.error(f"Failed to save CSV to {HISTORICAL_DATA_CSV_FILE}: {e}")

# =========================
# GEOCODING
# =========================
def build_location_cache():
    """Geocode all locations and save to cache."""
    logging.info("Building location cache...")
    geolocator = Nominatim(user_agent="weather_monitor_github_action")
    cache = {"version": hash_locations(LOCATIONS), "locations": {}}

    for place in LOCATIONS:
        try:
            logging.info(f"Geocoding: {place}")
            location = geolocator.geocode(place, timeout=10)
            if location:
                cache["locations"][place] = {"lat": location.latitude, "lon": location.longitude}
            else:
                logging.warning(f"Could not geocode: {place}")
            time.sleep(1)  # Respect Nominatim rate limit
        except (GeocoderTimedOut, GeocoderUnavailable) as e:
            logging.error(f"Geocoding timeout/unavailable for {place}: {e}")
        except Exception as e:
            logging.error(f"Geocoding error for {place}: {e}")

    save_json(LOCATION_CACHE_FILE, cache)
    logging.info("Location cache built.")
    return cache

def get_location_cache():
    """Retrieve location cache, rebuilding if outdated or missing."""
    cache = load_json(LOCATION_CACHE_FILE)
    current_hash = hash_locations(LOCATIONS)
    
    if not cache or cache.get("version") != current_hash:
        logging.info("Location cache missing or outdated (version mismatch). Rebuilding...")
        return build_location_cache()
        
    # Verify all locations are present in cache (integrity check)
    if not all(loc in cache.get("locations", {}) for loc in LOCATIONS):
        logging.info("Location cache incomplete. Rebuilding...")
        return build_location_cache()

    logging.info("Location cache loaded successfully.")
    return cache

# =========================
# WEATHER & FORECAST
# =========================
def fetch_weather(lat, lon):
    """Fetch current weather from OpenWeatherMap."""
    if not API_KEY:
        logging.error("API Key not found!")
        return None

    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"lat": lat, "lon": lon, "appid": API_KEY, "units": "metric"}
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        main = data["main"]
        weather_desc = data["weather"][0]["description"].capitalize()
        
        return {
            "temp": main["temp"],
            "feels_like": main["feels_like"],
            "temp_min": main["temp_min"],
            "temp_max": main["temp_max"],
            "humidity": main["humidity"],
            "wind_speed": data.get("wind", {}).get("speed", 0),
            "clouds": data.get("clouds", {}).get("all", 0),
            "description": weather_desc,
            "precipitation": data.get("rain", {}).get("1h", data.get("rain", {}).get("3h", 0))
        }
    except requests.exceptions.RequestException as e:
        logging.error(f"Weather API connection error: {e}")
    except KeyError as e:
        logging.error(f"Weather API response parsing error (missing key): {e}")
    except Exception as e:
        logging.error(f"Unexpected error fetching weather: {e}")
    return None

def fetch_air_pollution(lat, lon):
    if not API_KEY:
        return None
    try:
        url = "https://api.openweathermap.org/data/2.5/air_pollution"
        params = {"lat": lat, "lon": lon, "appid": API_KEY}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data["list"][0]["main"]["aqi"]
    except Exception as e:
        logging.error(f"Air pollution API error: {e}")
    return None

def fetch_uv_index(lat, lon):
    if not API_KEY:
        return None
    try:
        url = "https://api.openweathermap.org/data/2.5/uvi"
        params = {"lat": lat, "lon": lon, "appid": API_KEY}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get("value", 0)
    except Exception as e:
        logging.error(f"UV index API error: {e}")
    return None

def fetch_rain_probability(lat, lon, place):
    """Fetch 5-day forecast and calculate rain probability for the next 12 hours."""
    if not API_KEY:
        return None

    now = time.time()
    forecast_cache = load_json(FORECAST_CACHE_FILE)
    
    # Check cache validity
    cached_entry = forecast_cache.get(place)
    if cached_entry:
        cached_ts = cached_entry.get("timestamp", 0)
        data = cached_entry.get("data", {})
        
        # Check if cache is fresh (less than 2 hours old per requirement) AND has valid data structure
        if (now - cached_ts < FORECAST_REFRESH_INTERVAL) and "max_rain_prob" in data and "risk_level" in data:
            return data

    # Fetch new data
    try:
        url = "https://api.openweathermap.org/data/2.5/forecast"
        params = {"lat": lat, "lon": lon, "appid": API_KEY, "units": "metric"}
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        forecast_list = data.get("list", [])
        
        # Consider the next 4 intervals (3 hours each = 12 hours approx)
        next_12h = forecast_list[:4]
        if not next_12h:
            logging.warning(f"No forecast data available for {place}")
            return None

        # Calculate max Probability of Precipitation (pop)
        max_pop = max((item.get("pop", 0) for item in next_12h), default=0)
        
        if max_pop >= 0.7:
            risk = "HIGH"
        elif max_pop >= 0.4:
            risk = "MODERATE"
        else:
            risk = "LOW"

        summary = {
            "max_rain_prob": round(max_pop * 100),
            "risk_level": risk
        }
        
        # Update cache
        forecast_cache[place] = {
            "timestamp": now,
            "data": summary
        }
        save_json(FORECAST_CACHE_FILE, forecast_cache)
        
        return summary

    except requests.exceptions.RequestException as e:
        logging.error(f"Forecast API connection error for {place}: {e}")
    except Exception as e:
        logging.error(f"Forecast API error for {place}: {e}")
    
    return None

# =========================
# MAIN EXECUTION
# =========================
def main():
    if not API_KEY:
        logging.critical("OPENWEATHER_API_KEY environment variable not set. Exiting.")
        return

    try:
        location_cache = get_location_cache()
        locations_data = location_cache.get("locations", {})
        
        if not locations_data:
            logging.error("No locations found in cache. Exiting.")
            return

        logging.info(f"Starting weather update for {len(locations_data)} locations...")
        
        weather_results = []
        
        for place, coords in locations_data.items():
            lat, lon = coords["lat"], coords["lon"]
            
            weather = fetch_weather(lat, lon)
            rain = fetch_rain_probability(lat, lon, place)
            aqi = fetch_air_pollution(lat, lon)
            uv_index = fetch_uv_index(lat, lon)
            
            location_result = {
                "place": place,
                "temp": None,
                "feels_like": None,
                "humidity": None,
                "wind_speed": None,
                "clouds": None,
                "description": None,
                "rain_probability": None,
                "risk": "UNKNOWN",
                "precipitation": None,
                "aqi": aqi,
                "uv_index": uv_index
            }

            if weather:
                location_result.update({
                    "temp": weather['temp'],
                    "feels_like": weather['feels_like'],
                    "humidity": weather['humidity'],
                    "wind_speed": weather['wind_speed'],
                    "clouds": weather['clouds'],
                    "description": weather['description'],
                    "precipitation": weather['precipitation']
                })
                
                log_msg = f"{place}: {weather['temp']}°C, {weather['description']}"
            else:
                log_msg = f"{place}: Weather fetch failed"
                logging.warning(f"Failed to fetch weather for {place}")

            if rain:
                location_result.update({
                    "rain_probability": rain['max_rain_prob'],
                    "risk": rain['risk_level']
                })
                log_msg += f" | Rain Prob: {rain['max_rain_prob']}% ({rain['risk_level']})"
            else:
                log_msg += " | Rain data unavailable"

            logging.info(log_msg)
            weather_results.append(location_result)

        # Build final JSON output
        output_data = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "locations": weather_results
        }
        
        
        save_json(WEATHER_DATA_FILE, output_data)
        logging.info(f"Weather data saved to {WEATHER_DATA_FILE}")

        # Archive to historical data
        try:
            historical_data = load_historical_data()
            
            # Create snapshot with the same structure as output_data
            snapshot = {
                "generated_at": output_data["generated_at"],
                "locations": output_data["locations"]
            }
            
            historical_data.append(snapshot)
            save_json(HISTORICAL_DATA_FILE, historical_data)
            logging.info(f"Historical snapshot appended to {HISTORICAL_DATA_FILE} (Total snapshots: {len(historical_data)})")
            
            # Export to CSV format
            save_historical_csv(historical_data)
        except Exception as e:
            logging.error(f"Failed to update historical data: {e}")


    except Exception as e:
        logging.critical(f"Critical error in execution: {e}", exc_info=True)

if __name__ == "__main__":
    main()
