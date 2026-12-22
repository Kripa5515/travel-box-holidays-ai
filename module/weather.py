
# module/weather.py

import requests
import logging

from datetime import date, datetime, timedelta
from typing import Optional


# ==========================================================
# 1. CONFIGURATION
# ==========================================================

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

MAX_FORECAST_DAYS = 16

REQUEST_TIMEOUT = 20

logger = logging.getLogger(__name__)


# ==========================================================
# 2. WEATHER CODE MAPPING
# ==========================================================

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Thunderstorm with heavy hail"
}


# ==========================================================
# 3. LANGUAGE MAPPING
# ==========================================================

WEATHER_TRANSLATIONS = {

    "en": {
        "heading": "Weather forecast for",
        "temperature": "Temperature",
        "rain": "Rain probability",
        "wind": "Maximum wind speed",
        "condition": "Condition",
        "current": "Current weather",
        "humidity": "Humidity",
        "feels_like": "Feels like",
        "no_rain": "No significant rainfall expected",
        "packing": "Travel advice",
        "packing_text": "Carry comfortable clothes and check the latest forecast before travelling.",
        "ask_date": "Which date are you planning to travel?",
        "not_found": "Sorry, I could not find this location.",
        "past_date": "Weather forecast for past dates is not available through this forecast API.",
        "too_far": "Forecast is currently available only up to 16 days ahead.",
        "invalid_date": "Please provide a valid date in YYYY-MM-DD format.",
        "api_error": "Weather information is temporarily unavailable. Please try again later.",
        "range": "Forecast period",
        "source": "Weather data provided by Open-Meteo."
    },

    "hi": {
        "heading": "का मौसम पूर्वानुमान",
        "temperature": "तापमान",
        "rain": "बारिश की संभावना",
        "wind": "अधिकतम हवा की गति",
        "condition": "मौसम की स्थिति",
        "current": "वर्तमान मौसम",
        "humidity": "नमी",
        "feels_like": "महसूस होने वाला तापमान",
        "no_rain": "बारिश की विशेष संभावना नहीं है",
        "packing": "यात्रा सलाह",
        "packing_text": "आरामदायक कपड़े रखें और यात्रा से पहले मौसम जरूर जांचें।",
        "ask_date": "आप किस तारीख को यात्रा करना चाहते हैं?",
        "not_found": "माफ कीजिए, यह स्थान नहीं मिला।",
        "past_date": "इस API से पिछली तारीखों का मौसम पूर्वानुमान उपलब्ध नहीं है।",
        "too_far": "अभी अधिकतम 16 दिन आगे तक का पूर्वानुमान उपलब्ध है।",
        "invalid_date": "कृपया सही तारीख YYYY-MM-DD format में दें।",
        "api_error": "अभी मौसम की जानकारी उपलब्ध नहीं है। कृपया बाद में प्रयास करें।",
        "range": "पूर्वानुमान अवधि",
        "source": "मौसम डेटा Open-Meteo से प्राप्त किया गया है।"
    },

    "hinglish": {
        "heading": "ka weather forecast",
        "temperature": "Temperature",
        "rain": "Rain ki probability",
        "wind": "Maximum wind speed",
        "condition": "Weather condition",
        "current": "Current weather",
        "humidity": "Humidity",
        "feels_like": "Feels like",
        "no_rain": "Rainfall ki koi significant possibility nahi hai",
        "packing": "Travel advice",
        "packing_text": "Comfortable clothes rakhein aur travel se pehle latest forecast check karein.",
        "ask_date": "Aap kis date ko travel karna chahte hain?",
        "not_found": "Sorry, mujhe ye location nahi mili.",
        "past_date": "Past dates ka weather forecast is API se available nahi hai.",
        "too_far": "Abhi maximum 16 days aage tak ka forecast available hai.",
        "invalid_date": "Please valid date YYYY-MM-DD format mein provide karein.",
        "api_error": "Abhi weather information available nahi hai. Please baad mein try karein.",
        "range": "Forecast period",
        "source": "Weather data Open-Meteo se liya gaya hai."
    }
}


# ==========================================================
# 4. LOCATION SEARCH / GEOCODING
# ==========================================================

def get_location_coordinates(destination: str) -> dict:

    """
    Convert city/destination name into latitude and longitude.

    Example:
        Goa -> latitude, longitude
        Kashmir -> location search result

    Note:
        For large regions such as Kashmir, a specific city
        like Srinagar or Gulmarg gives a more useful forecast.
    """

    if not destination or not destination.strip():
        raise ValueError("Destination is required.")

    params = {
        "name": destination.strip(),
        "count": 5,
        "language": "en",
        "format": "json"
    }

    response = requests.get(
        GEOCODING_URL,
        params=params,
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    results = data.get("results", [])

    if not results:
        raise ValueError(
            f"Location not found: {destination}"
        )

    location = results[0]

    return {
        "name": location.get("name"),
        "country": location.get("country"),
        "admin1": location.get("admin1"),
        "latitude": location.get("latitude"),
        "longitude": location.get("longitude"),
        "timezone": location.get("timezone")
    }


# ==========================================================
# 5. FETCH WEATHER FORECAST
# ==========================================================

def fetch_weather_data(
    destination: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    forecast_days: int = 7
) -> dict:

    """
    Fetch daily forecast from Open-Meteo.

    Supports:
        - Current day
        - Next 7 days
        - Custom travel dates within 16 days

    Dates:
        YYYY-MM-DD
    """

    today = date.today()

    if start_date:

        try:
            start = date.fromisoformat(start_date)
        except ValueError:
            raise ValueError("Invalid start date.")

    else:
        start = today

    if end_date:

        try:
            end = date.fromisoformat(end_date)
        except ValueError:
            raise ValueError("Invalid end date.")

    else:

        end = start + timedelta(
            days=forecast_days - 1
        )

    # ------------------------------------------------------
    # DATE VALIDATION
    # ------------------------------------------------------

    if start < today:

        raise ValueError("PAST_DATE")

    if end < start:

        raise ValueError(
            "End date cannot be earlier than start date."
        )

    maximum_date = today + timedelta(
        days=MAX_FORECAST_DAYS - 1
    )

    if end > maximum_date:

        raise ValueError("FORECAST_LIMIT")

    # ------------------------------------------------------
    # LOCATION
    # ------------------------------------------------------

    location = get_location_coordinates(destination)

    # ------------------------------------------------------
    # API PARAMETERS
    # ------------------------------------------------------

    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max,"
            "wind_speed_10m_max"
        ),
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "is_day,"
            "precipitation,"
            "weather_code,"
            "wind_speed_10m"
        ),
        "timezone": "auto",
        "start_date": start.isoformat(),
        "end_date": end.isoformat()
    }

    response = requests.get(
        FORECAST_URL,
        params=params,
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    return {
        "location": location,
        "current": data.get("current", {}),
        "daily": data.get("daily", {}),
        "timezone": data.get("timezone")
    }


# ==========================================================
# 6. GET WEATHER DESCRIPTION
# ==========================================================

def get_weather_description(weather_code: int) -> str:

    return WEATHER_CODES.get(
        weather_code,
        "Weather information unavailable"
    )


# ==========================================================
# 7. FORMAT CURRENT WEATHER
# ==========================================================

def format_current_weather(
    destination: str,
    weather_data: dict,
    language: str = "hinglish"
) -> str:

    """
    Generate current weather response without LLM.
    """

    translations = WEATHER_TRANSLATIONS.get(
        language,
        WEATHER_TRANSLATIONS["hinglish"]
    )

    current = weather_data.get("current", {})

    if not current:
        return translations["api_error"]

    condition = get_weather_description(
        current.get("weather_code", -1)
    )

    temperature = current.get("temperature_2m", "N/A")

    humidity = current.get("relative_humidity_2m", "N/A")

    feels_like = current.get("apparent_temperature", "N/A")

    wind = current.get("wind_speed_10m", "N/A")

    return f"""
{translations["current"]}: {destination}

{translations["condition"]}: {condition}

{translations["temperature"]}: {temperature}°C

{translations["feels_like"]}: {feels_like}°C

{translations["humidity"]}: {humidity}%

{translations["wind"]}: {wind} km/h

{translations["source"]}
"""


# ==========================================================
# 8. FORMAT DAILY WEATHER FORECAST
# ==========================================================

def format_weather_response(
    destination: str,
    weather_data: dict,
    language: str = "hinglish",
    package_title: Optional[str] = None
) -> str:

    """
    Convert Open-Meteo JSON response into readable text.

    No LLM call.
    """

    translations = WEATHER_TRANSLATIONS.get(
        language,
        WEATHER_TRANSLATIONS["hinglish"]
    )

    daily = weather_data.get("daily", {})

    dates = daily.get("time", [])

    if not dates:

        return translations["api_error"]

    response = []

    response.append(
        f"{destination} {translations['heading']}"
    )

    if package_title:

        response.append(
            f"Package: {package_title}"
        )

    response.append("")

    response.append(
        f"{translations['range']}: "
        f"{dates[0]} to {dates[-1]}"
    )

    response.append("")

    for index, forecast_date in enumerate(dates):

        weather_code = daily["weather_code"][index]

        condition = get_weather_description(
            weather_code
        )

        min_temp = daily["temperature_2m_min"][index]

        max_temp = daily["temperature_2m_max"][index]

        rain = daily["precipitation_probability_max"][index]

        wind = daily["wind_speed_10m_max"][index]

        response.append(
            f"""
Date: {forecast_date}

{translations['condition']}: {condition}

{translations['temperature']}: {min_temp}°C - {max_temp}°C

{translations['rain']}: {rain}%

{translations['wind']}: {wind} km/h

-------------------------
"""
        )

    response.append(
        f"{translations['packing']}: "
        f"{translations['packing_text']}"
    )

    response.append("")

    response.append(
        translations["source"]
    )

    return "\n".join(response)


# ==========================================================
# 9. MAIN WEATHER FUNCTION
# ==========================================================

def get_weather_forecast(
    destination: str,
    travel_date: Optional[str] = None,
    end_date: Optional[str] = None,
    package_title: Optional[str] = None,
    forecast_days: int = 7,
    language: str = "hinglish"
) -> str:
    """
    Main weather function.

    Scenario 1:
        Direct destination weather.

    Scenario 2:
        Package-based weather.

    Scenario 3:
        Missing travel date -> Ask user for date.

    Scenario 4:
        No travel date but forecast_days supplied -> Next N days.
    """

    translations = WEATHER_TRANSLATIONS.get(
        language,
        WEATHER_TRANSLATIONS["hinglish"]
    )

    # ------------------------------------------------------
    # STEP 1: VALIDATE DESTINATION
    # ------------------------------------------------------

    if not destination:

        return (
            "Please destination provide karein, "
            "jaise Goa, Delhi ya Srinagar."
        )

    # ------------------------------------------------------
    # STEP 2: MISSING DATE
    # ------------------------------------------------------

    if not travel_date and not end_date:

        # For package-based queries, ask travel date.
        if package_title:

            return translations["ask_date"]

        # For direct weather queries, use next 7 days.
        travel_date = date.today().isoformat()

        end_date = (
            date.today() +
            timedelta(days=forecast_days - 1)
        ).isoformat()

    # ------------------------------------------------------
    # STEP 3: FETCH WEATHER
    # ------------------------------------------------------

    try:

        weather_data = fetch_weather_data(
            destination=destination,
            start_date=travel_date,
            end_date=end_date,
            forecast_days=forecast_days
        )

        # --------------------------------------------------
        # STEP 4: FORMAT RESPONSE
        # --------------------------------------------------

        if travel_date == date.today().isoformat() and end_date == travel_date:

            return format_current_weather(
                destination=destination,
                weather_data=weather_data,
                language=language
            )

        return format_weather_response(
            destination=destination,
            weather_data=weather_data,
            language=language,
            package_title=package_title
        )

    except ValueError as error:

        error_message = str(error)

        if error_message == "PAST_DATE":

            return translations["past_date"]

        if error_message == "FORECAST_LIMIT":

            return translations["too_far"]

        if "Location not found" in error_message:

            return translations["not_found"]

        logger.warning(
            "Weather validation error: %s",
            error_message
        )

        return translations["invalid_date"]

    except requests.RequestException:

        logger.exception(
            "Open-Meteo API request failed."
        )

        return translations["api_error"]

    except Exception:

        logger.exception(
            "Unexpected weather error."
        )

        return translations["api_error"]