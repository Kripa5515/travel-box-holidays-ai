# module/summarizer.py
from module.sql_executor import llm

def generate_final_trip_summary(package_title: str, duration: str, price: str, places_info: str, weather_info: str, travel_date: str) -> str:
    """Package details, famous places, aur weather info ko combine karke ek final attractive trip summary banata hai."""
    prompt = f"""
You are a professional travel consultant. Create an exciting, polished final travel summary for the user.

Details provided:
- Package: {package_title}
- Duration: {duration}
- Price: {price}
- Travel Date: {travel_date}
- Famous Places / Itinerary: {places_info}
- Weather Outlook: {weather_info}

Task:
Combine these into a cohesive, beautifully formatted final travel plan summary that welcomes the user, highlights what they will experience, shows the weather, and wraps up nicely with website links and support contact info from config.
"""
    response = llm.invoke([{"role": "user", "content": prompt}])
    return response.content