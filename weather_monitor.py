
import os
import time
import json
import csv
import logging
import hashlib
import requests
from collections import deque
from datetime import datetime, timezone
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderUnavailable

# =========================
# CONFIGURATION
# =========================
# API Key from environment variable
API_KEY = os.environ.get("OPENWEATHER_API_KEY")

LOCATIONS = [

  "Aba, Abia, Nigeria",
  "Umuahia, Abia, Nigeria",
  "Mubi, Adamawa, Nigeria",
  "Yola, Adamawa, Nigeria",
  "Eket, Akwa Ibom, Nigeria",
  "Ikot Ekpene, Akwa Ibom, Nigeria",
  "Uyo, Akwa Ibom, Nigeria",
  "Awka, Anambra, Nigeria",
  "Bauchi, Bauchi, Nigeria",
  "Tafawa Balewa, Bauchi, Nigeria",
  "Yenagoa, Bayelsa, Nigeria",
  "Gboko, Benue, Nigeria",
  "Makurdi, Benue, Nigeria",
  "Oju, Benue, Nigeria",
  "Otukpo, Benue, Nigeria",
  "Zaki-Biam, Benue, Nigeria",
  "Calabar, Cross River, Nigeria",
  "Ikom, Cross River, Nigeria",
  "Obudu, Cross River, Nigeria",
  "Abraka, Delta, Nigeria",
  "Asaba, Delta, Nigeria",
  "Oghara, Delta, Nigeria",
  "Ughelli, Delta, Nigeria",
  "Warri, Delta, Nigeria",
  "Abakaliki, Ebonyi, Nigeria",
  "Afikpo, Ebonyi, Nigeria",
  "Benin City, Edo, Nigeria",
  "Igarra, Edo, Nigeria",
  "Igueben, Edo, Nigeria",
  "Okada, Edo, Nigeria",
  "Ado Ekiti, Ekiti, Nigeria",
  "Enugu, Enugu, Nigeria",
  "Nsukka, Enugu, Nigeria",
  "Abaji, FCT, Nigeria",
  "Abuja, FCT, Nigeria",
  "Gombe, Gombe, Nigeria",
  "Kaltungo, Gombe, Nigeria",
  "Owerri, Imo, Nigeria",
  "Dutse, Jigawa, Nigeria",
  "Hadejia, Jigawa, Nigeria",
  "Kazaure, Jigawa, Nigeria",
  "Kaduna, Kaduna, Nigeria",
  "Kafanchan, Kaduna, Nigeria",
  "Saminaka, Kaduna, Nigeria",
  "Zaria, Kaduna, Nigeria",
  "Kano, Kano, Nigeria",
  "Funtua, Katsina, Nigeria",
  "Katsina, Katsina, Nigeria",
  "Argungu, Kebbi, Nigeria",
  "Birnin Kebbi, Kebbi, Nigeria",
  "Kamba, Kebbi, Nigeria",
  "Yauri, Kebbi, Nigeria",
  "Zuru, Kebbi, Nigeria",
  "Ankpa, Kogi, Nigeria",
  "Anyigba, Kogi, Nigeria",
  "Egbe, Kogi, Nigeria",
  "Idah, Kogi, Nigeria",
  "Kabba, Kogi, Nigeria",
  "Lokoja, Kogi, Nigeria",
  "Ilorin, Kwara, Nigeria",
  "Jebba, Kwara, Nigeria",
  "Lafiagi, Kwara, Nigeria",
  "Ajegunle, Lagos, Nigeria",
  "Badagry, Lagos, Nigeria",
  "Ikeja, Lagos, Nigeria",
  "Ikorodu, Lagos, Nigeria",
  "Ikotun, Lagos, Nigeria",
  "Akwanga, Nasarawa, Nigeria",
  "Karu, Nasarawa, Nigeria",
  "Lafia, Nasarawa, Nigeria",
  "Bida, Niger, Nigeria",
  "Kontagora, Niger, Nigeria",
  "Madalla, Niger, Nigeria",
  "Minna, Niger, Nigeria",
  "New Bussa, Niger, Nigeria",
  "Zungeru, Niger, Nigeria",
  "Abeokuta, Ogun, Nigeria",
  "Ifo, Ogun, Nigeria",
  "Ijebu Ode, Ogun, Nigeria",
  "Ota, Ogun, Nigeria",
  "Sagamu, Ogun, Nigeria",
  "Akungba Akoko, Ondo, Nigeria",
  "Akure, Ondo, Nigeria",
  "Ondo, Ondo, Nigeria",
  "Ore, Ondo, Nigeria",
  "Ikire, Osun, Nigeria",
  "Ila Orangun, Osun, Nigeria",
  "Ile-Ife, Osun, Nigeria",
  "Osogbo, Osun, Nigeria",
  "Ibadan, Oyo, Nigeria",
  "Igboho, Oyo, Nigeria",
  "Ogbomosho, Oyo, Nigeria",
  "Okeho, Oyo, Nigeria",
  "Oyo, Oyo, Nigeria",
  "Saki, Oyo, Nigeria",
  "Jos, Plateau, Nigeria",
  "Port Harcourt, Rivers, Nigeria",
  "Sokoto, Sokoto, Nigeria",
  "Jalingo, Taraba, Nigeria",
  "Mutum Biyu, Taraba, Nigeria",
  "Ohafia, Abia, Nigeria",
  "Ikot Abasi, Akwa Ibom, Nigeria",
  "Aguleri, Anambra, Nigeria",
  "Nnewi, Anambra, Nigeria",
  "Uga, Anambra, Nigeria",
  "Katsina-Ala, Benue, Nigeria",
  "Ugbokolo, Benue, Nigeria",
  "Akamkpa, Cross River, Nigeria",
  "Obubra, Cross River, Nigeria",
  "Ogoja, Cross River, Nigeria",
  "Agbor, Delta, Nigeria",
  "Ibusa, Delta, Nigeria",
  "Kwale, Delta, Nigeria",
  "Oleh, Delta, Nigeria",
  "Patani, Delta, Nigeria",
  "Onueke, Ebonyi, Nigeria",
  "Afuze, Edo, Nigeria",
  "Agenebode, Edo, Nigeria",
  "Auchi, Edo, Nigeria",
  "Ikole, Ekiti, Nigeria",
  "Ise-Ekiti, Ekiti, Nigeria",
  "Otun-Ekiti, Ekiti, Nigeria",
  "Oji River, Enugu, Nigeria",
  "Bwari, FCT, Nigeria",
  "Gwagwalada, FCT, Nigeria",
  "Mbaise, Imo, Nigeria",
  "Mbano, Imo, Nigeria",
  "Bichi, Kano, Nigeria",
  "Daura, Katsina, Nigeria",
  "Jega, Kebbi, Nigeria",
  "Isanlu, Kogi, Nigeria",
  "Obajana, Kogi, Nigeria",
  "Okene, Kogi, Nigeria",
  "Ajasse Ipo, Kwara, Nigeria",
  "Patigi, Kwara, Nigeria",
  "Ajangbadi, Lagos, Nigeria",
  "Ibeju-Lekki, Lagos, Nigeria",
  "Keffi, Nasarawa, Nigeria",
  "Kuta, Niger, Nigeria",
  "Mokwa, Niger, Nigeria",
  "Atan, Ogun, Nigeria",
  "Ayetoro, Ogun, Nigeria",
  "Ilaro, Ogun, Nigeria",
  "Igbara-Oke, Ondo, Nigeria",
  "Okitipupa, Ondo, Nigeria",
  "Owo, Ondo, Nigeria",
  "Ejigbo, Osun, Nigeria",
  "Ijebu-Jesa, Osun, Nigeria",
  "Ile-Ogbo, Osun, Nigeria",
  "Eruwa, Oyo, Nigeria",
  "Igbeti, Oyo, Nigeria",
  "Iseyin, Oyo, Nigeria",
  "Bori, Rivers, Nigeria",
  "Elele, Rivers, Nigeria",
  "Igwuruta, Rivers, Nigeria",
  "Obigbo, Rivers, Nigeria",
  "Zing, Taraba, Nigeria"
]

# Fallback coordinates for locations that Nominatim fails to geocode
FALLBACK_COORDINATES = {
    "Anyigba, Kogi, Nigeria": {"lat": 7.4934, "lon": 7.1736},
    "Madalla, Niger, Nigeria": {"lat": 9.1044, "lon": 7.2133},
    "Patigi, Kwara, Nigeria": {"lat": 8.7285, "lon": 5.7556},
    "Ijebu-Jesa, Osun, Nigeria": {"lat": 7.6828, "lon": 4.8144},
}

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
    """Geocode all locations and save to cache, reusing existing entries and fallbacks."""
    logging.info("Building location cache...")
    existing_locations = load_json(LOCATION_CACHE_FILE).get("locations", {})
    geolocator = Nominatim(user_agent="weather_monitor_github_action")
    cache = {"version": hash_locations(LOCATIONS), "locations": {}}

    for place in LOCATIONS:
        if place in existing_locations:
            cache["locations"][place] = existing_locations[place]
            continue

        try:
            logging.info(f"Geocoding: {place}")
            location = geolocator.geocode(place, timeout=10)
            if location:
                cache["locations"][place] = {"lat": location.latitude, "lon": location.longitude}
            elif place in FALLBACK_COORDINATES:
                logging.info(f"Using fallback coordinates for: {place}")
                cache["locations"][place] = FALLBACK_COORDINATES[place]
            else:
                logging.warning(f"Could not geocode: {place}")
            time.sleep(1)  # Respect Nominatim rate limit
        except (GeocoderTimedOut, GeocoderUnavailable) as e:
            logging.error(f"Geocoding timeout/unavailable for {place}: {e}")
            if place in FALLBACK_COORDINATES:
                logging.info(f"Using fallback coordinates for: {place}")
                cache["locations"][place] = FALLBACK_COORDINATES[place]
        except Exception as e:
            logging.error(f"Geocoding error for {place}: {e}")
            if place in FALLBACK_COORDINATES:
                logging.info(f"Using fallback coordinates for: {place}")
                cache["locations"][place] = FALLBACK_COORDINATES[place]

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
# Free tier allows 60 calls/minute; stay safely under it with both a per-minute cap and spacing.
MAX_CALLS_PER_MINUTE = 50
MIN_CALL_INTERVAL = 1.1
_request_timestamps = deque()


def _openweather_get(url, params, timeout=10):
    """Perform a rate-limited GET request to OpenWeatherMap (< 60 rpm)."""
    now = time.monotonic()

    if _request_timestamps:
        elapsed_since_last = now - _request_timestamps[-1]
        if elapsed_since_last < MIN_CALL_INTERVAL:
            time.sleep(MIN_CALL_INTERVAL - elapsed_since_last)
            now = time.monotonic()

    while len(_request_timestamps) >= MAX_CALLS_PER_MINUTE:
        oldest = _request_timestamps[0]
        window_elapsed = now - oldest
        if window_elapsed < 60.0:
            time.sleep(60.0 - window_elapsed + 0.1)
            now = time.monotonic()
        else:
            _request_timestamps.popleft()

    _request_timestamps.append(time.monotonic())
    response = requests.get(url, params=params, timeout=timeout)

    if response.status_code == 429:
        logging.warning("OpenWeatherMap rate limit (429) hit. Waiting 65s before retrying...")
        time.sleep(65)
        _request_timestamps.append(time.monotonic())
        response = requests.get(url, params=params, timeout=timeout)

    return response


def fetch_weather(lat, lon):
    """Fetch current weather from OpenWeatherMap."""
    if not API_KEY:
        logging.error("API Key not found!")
        return None

    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"lat": lat, "lon": lon, "appid": API_KEY, "units": "metric"}
        
        response = _openweather_get(url, params=params, timeout=10)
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
        response = _openweather_get(url, params=params, timeout=10)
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
        response = _openweather_get(url, params=params, timeout=10)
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
        
        response = _openweather_get(url, params=params, timeout=10)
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
